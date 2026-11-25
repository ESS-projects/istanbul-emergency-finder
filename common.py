import time
from pathlib import Path

import pandas as pd
import requests
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).parent
OUTPUT_DIR = ROOT / "output"
COLUMNS = ["Ad", "Tür", "İlçe", "Adres", "Telefon", "Enlem", "Boylam", "Kaynak"]
USER_AGENT = "istanbul-emergency-finder/1.0 (+https://github.com/ESS-projects/istanbul-emergency-finder)"

_UPPER = {"i": "İ", "ı": "I"}
_LOWER = {"I": "ı", "İ": "i"}


def tr_lower(text: str) -> str:
    return "".join(_LOWER.get(ch, ch) for ch in text).lower()


def tr_title(text) -> str:
    if not isinstance(text, str) or not text.strip():
        return ""
    words = tr_lower(text.strip()).split()
    return " ".join(_UPPER.get(w[0], w[0].upper()) + w[1:] for w in words)


def to_frame(rows: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(rows, columns=COLUMNS)
    df = df.drop_duplicates(subset=["Ad", "İlçe"]).sort_values(["İlçe", "Ad"])
    return df.reset_index(drop=True)


def http_get(url: str, retries: int = 3, timeout: int = 60) -> requests.Response:
    for attempt in range(retries):
        try:
            response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout)
            response.raise_for_status()
            return response
        except requests.RequestException:
            if attempt == retries - 1:
                raise
            time.sleep(2 ** (attempt + 1))


def save_excel(sheets: dict[str, pd.DataFrame], filename: str) -> Path:
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / filename
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        for name, df in sheets.items():
            df.to_excel(writer, sheet_name=name, index=False)
            sheet = writer.sheets[name]
            sheet.freeze_panes = "A2"
            sheet.auto_filter.ref = sheet.dimensions
            for index, column in enumerate(df.columns, start=1):
                longest = df[column].astype(str).str.len().max() if len(df) else 0
                sheet.column_dimensions[get_column_letter(index)].width = min(max(longest, len(column)) + 2, 60)
    return path
