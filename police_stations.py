import time

import pandas as pd
import requests

from common import USER_AGENT, save_excel, to_frame, tr_lower

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]
QUERY = """
[out:json][timeout:180];
area["ISO3166-2"="TR-34"]->.ist;
rel(area.ist)["boundary"="administrative"]["admin_level"="6"];
map_to_area->.districts;
foreach.districts->.d(
  .d out tags;
  nwr(area.d)["amenity"="police"]["name"];
  out center tags;
);
"""
KEYWORDS = ("polis", "karakol", "emniyet", "jandarma", "asayiş", "şube")


def run_query(query: str = QUERY) -> dict:
    last_error = None
    for endpoint in OVERPASS_ENDPOINTS:
        for attempt in range(2):
            try:
                response = requests.post(
                    endpoint, data={"data": query}, headers={"User-Agent": USER_AGENT}, timeout=240
                )
                if response.ok and response.text.lstrip().startswith("{"):
                    return response.json()
                last_error = f"{endpoint}: HTTP {response.status_code}"
            except requests.RequestException as error:
                last_error = f"{endpoint}: {error}"
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"Overpass API'ye ulaşılamadı ({last_error})")


def build_address(tags: dict, district: str) -> str:
    street = " ".join(filter(None, [tags.get("addr:street"), tags.get("addr:housenumber")])) if tags.get("addr:street") else ""
    parts = [tags.get("addr:full") or street, tags.get("addr:suburb"), f"{district}/İstanbul"]
    return ", ".join(p for p in parts if p)


def parse_elements(elements: list[dict]) -> pd.DataFrame:
    rows, district = [], ""
    for element in elements:
        tags = element.get("tags", {})
        if element["type"] == "area":
            district = tags.get("name", "")
            continue
        name = tags.get("name", "")
        if not any(k in tr_lower(name) for k in KEYWORDS):
            continue
        center = element.get("center", element)
        rows.append(
            {
                "Ad": name,
                "Tür": "Polis",
                "İlçe": district,
                "Adres": build_address(tags, district),
                "Telefon": tags.get("phone") or tags.get("contact:phone"),
                "Enlem": center.get("lat"),
                "Boylam": center.get("lon"),
                "Kaynak": "OpenStreetMap",
            }
        )
    return to_frame(rows)


def fetch() -> pd.DataFrame:
    return parse_elements(run_query()["elements"])


if __name__ == "__main__":
    df = fetch()
    path = save_excel({"Polis": df}, "polis_merkezleri.xlsx")
    print(f"{len(df)} polis merkezi -> {path}")
