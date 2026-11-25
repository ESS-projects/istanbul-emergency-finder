import argparse

import pandas as pd

import fire_stations
import hospitals
import police_stations
from common import OUTPUT_DIR, save_excel
from emergency_map import build_map, fill_missing_coordinates

SOURCES = {
    "Hastaneler": hospitals.fetch,
    "Polis": police_stations.fetch,
    "İtfaiye": fire_stations.scrape,
}
KINDS = {"Hastaneler": "Hastane", "Polis": "Polis", "İtfaiye": "İtfaiye"}


def main() -> None:
    parser = argparse.ArgumentParser(description="İstanbul'daki hastane, polis ve itfaiye noktalarını toplar.")
    parser.add_argument("--only", choices=list(SOURCES), nargs="+", help="Sadece seçilen kaynakları çalıştır")
    parser.add_argument("--map", action="store_true", help="output/harita.html haritasını da üret")
    args = parser.parse_args()

    sheets = {}
    for name, fetch in SOURCES.items():
        if args.only and name not in args.only:
            continue
        try:
            sheets[name] = fetch()
            print(f"✓ {name}: {len(sheets[name])} kayıt")
        except Exception as error:
            print(f"✗ {name} alınamadı: {error}")

    if not sheets:
        raise SystemExit("Hiç veri alınamadı.")

    combined = pd.concat(sheets.values(), ignore_index=True)
    if args.map:
        combined = fill_missing_coordinates(combined)
        sheets = {name: combined[combined["Tür"] == KINDS[name]].reset_index(drop=True) for name in sheets}
        build_map(combined, OUTPUT_DIR / "harita.html")
        print(f"Harita -> {OUTPUT_DIR / 'harita.html'}")

    path = save_excel({"Tümü": combined, **sheets}, "istanbul_acil_noktalar.xlsx")
    print(f"Toplam {len(combined)} kayıt -> {path}")


if __name__ == "__main__":
    main()
