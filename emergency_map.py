import argparse
import json
import time
from pathlib import Path

import folium
import pandas as pd
import requests

from common import OUTPUT_DIR, USER_AGENT

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
ISTANBUL_VIEWBOX = "27.95,41.60,29.95,40.80"
CACHE_FILE = OUTPUT_DIR / ".geocode_cache.json"
STYLES = {
    "Hastane": {"color": "#d62828", "label": "Hastaneler"},
    "Polis": {"color": "#1d4ed8", "label": "Polis merkezleri"},
    "İtfaiye": {"color": "#f77f00", "label": "İtfaiye istasyonları"},
}


def _load_cache() -> dict:
    if CACHE_FILE.exists():
        return json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    return {}


def geocode(query: str, cache: dict) -> list[float] | None:
    if query not in cache:
        params = {"q": query, "format": "json", "limit": 1, "countrycodes": "tr",
                  "viewbox": ISTANBUL_VIEWBOX, "bounded": 1}
        response = requests.get(NOMINATIM_URL, params=params, headers={"User-Agent": USER_AGENT}, timeout=30)
        time.sleep(1.1)
        results = response.json() if response.ok else []
        cache[query] = [float(results[0]["lat"]), float(results[0]["lon"])] if results else None
    return cache[query]


def fill_missing_coordinates(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    missing = df[df["Enlem"].isna()]
    if missing.empty:
        return df
    cache = _load_cache()
    print(f"{len(missing)} kayıt için koordinat aranıyor (Nominatim, ~1 sn/istek)...")
    try:
        for index, row in missing.iterrows():
            queries = [f"{row['Ad']}, {row['İlçe']}, İstanbul", row["Adres"], f"{row['İlçe']}, İstanbul"]
            for query in queries:
                point = geocode(query, cache)
                if point:
                    df.loc[index, ["Enlem", "Boylam"]] = point
                    break
    finally:
        OUTPUT_DIR.mkdir(exist_ok=True)
        CACHE_FILE.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
    return df


def _popup(row: pd.Series) -> str:
    lines = [f"<b>{row['Ad']}</b>", row["Adres"]]
    if isinstance(row["Telefon"], str) and row["Telefon"]:
        lines.append(f"☎ {row['Telefon']}")
    return "<br>".join(str(line) for line in lines if isinstance(line, str))


def build_map(df: pd.DataFrame, path: Path) -> Path:
    fmap = folium.Map(location=[41.04, 28.98], zoom_start=10, tiles="OpenStreetMap")
    for kind, style in STYLES.items():
        subset = df[(df["Tür"] == kind) & df["Enlem"].notna()]
        layer = folium.FeatureGroup(name=f"{style['label']} ({len(subset)})")
        for _, row in subset.iterrows():
            folium.CircleMarker(
                location=[row["Enlem"], row["Boylam"]],
                radius=5,
                color=style["color"],
                fill=True,
                fill_opacity=0.8,
                weight=1,
                tooltip=row["Ad"],
                popup=folium.Popup(_popup(row), max_width=300),
            ).add_to(layer)
        layer.add_to(fmap)
    folium.LayerControl(collapsed=False).add_to(fmap)
    fmap.save(path)
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Excel çıktısından interaktif harita üretir.")
    parser.add_argument("excel", nargs="?", default=str(OUTPUT_DIR / "istanbul_acil_noktalar.xlsx"))
    args = parser.parse_args()

    data = pd.read_excel(args.excel, sheet_name="Tümü")
    data = fill_missing_coordinates(data)
    print(f"Harita -> {build_map(data, OUTPUT_DIR / 'harita.html')}")
