from io import BytesIO

import pandas as pd

from common import http_get, save_excel, to_frame, tr_title

DATASET_API = "https://data.ibb.gov.tr/api/3/action/package_show?id=istanbul-saglik-kurum-ve-kuruluslari-verisi"
HOSPITAL_TYPES = {
    "Devlet Hastanesi",
    "Şehir Hastanesi",
    "Eğitim Araştırma Hastanesi",
    "Üniversite Hastanesi",
    "Kadın Doğum ve Çocuk Hastanesi",
    "Özel Hastane",
}


def dataset_url() -> str:
    resources = http_get(DATASET_API).json()["result"]["resources"]
    return next(r["url"] for r in resources if r["format"].upper() in {"XLSX", "XLS"})


def filter_hospitals(raw: pd.DataFrame) -> pd.DataFrame:
    hospitals = raw[raw["Alt Kategori"].isin(HOSPITAL_TYPES)]
    rows = [
        {
            "Ad": " ".join(str(r["Sağlık Tesisi Adı"]).split()),
            "Tür": "Hastane",
            "İlçe": tr_title(r["İlçe Adı"]),
            "Adres": r["ADRES"],
            "Telefon": None,
            "Enlem": r["Latitude"],
            "Boylam": r["Longitude"],
            "Kaynak": f"İBB Açık Veri ({r['Alt Kategori']})",
        }
        for _, r in hospitals.iterrows()
    ]
    return to_frame(rows)


def fetch() -> pd.DataFrame:
    raw = pd.read_excel(BytesIO(http_get(dataset_url(), timeout=120).content))
    return filter_hospitals(raw)


if __name__ == "__main__":
    df = fetch()
    path = save_excel({"Hastaneler": df}, "hastaneler.xlsx")
    print(f"{len(df)} hastane -> {path}")
