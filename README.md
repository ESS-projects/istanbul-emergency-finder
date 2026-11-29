# Istanbul Emergency Finder

Collects every **hospital, police station and fire station in Istanbul** into a single Excel file and an interactive map.

![Map preview](docs/map.png)

> İstanbul'daki tüm hastane, polis merkezi ve itfaiye istasyonlarını tek bir Excel dosyasında ve interaktif bir haritada toplar.

## What it collects

| Type | Source | Method | Records* |
|---|---|---|---|
| Fire stations | [itfaiye.ibb.gov.tr](https://itfaiye.ibb.gov.tr/tr/istasyonlar.html) | Web scraping with Selenium | 136 |
| Hospitals | [İBB Open Data Portal](https://data.ibb.gov.tr/dataset/istanbul-saglik-kurum-ve-kuruluslari-verisi) | Dataset download (CKAN API) | 438 |
| Police stations | [OpenStreetMap](https://www.openstreetmap.org) | Overpass API | ~140 |

<sub>*Counts from November 2026. OpenStreetMap data changes over time, so the police count varies slightly between runs.</sub>

Every record has the same columns: `Ad, Tür, İlçe, Adres, Telefon, Enlem, Boylam, Kaynak`.
Fire stations have no coordinates in the source, so they are geocoded with Nominatim when the map is generated. Results are cached.

## Quick start

```bash
git clone https://github.com/ESS-projects/istanbul-emergency-finder.git
cd istanbul-emergency-finder
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Google Chrome must be installed for the fire station scraper. Selenium downloads the matching driver automatically.
Chrome runs in the background. Add `--show-browser` to `fire_stations.py` to watch it.

### Run everything

```bash
python main.py            # -> output/istanbul_acil_noktalar.xlsx
python main.py --map      # also builds output/harita.html
python main.py --only Hastaneler Polis
```

The combined Excel file has one sheet per type plus a `Tümü` (all) sheet.

### Run a single source

```bash
python fire_stations.py   # -> output/itfaiye_istasyonlari.xlsx
python hospitals.py       # -> output/hastaneler.xlsx
python police_stations.py # -> output/polis_merkezleri.xlsx
python emergency_map.py   # map from an existing combined Excel file
```

### Tests

```bash
pytest
```

## Project structure

```
├── main.py              # runs all sources, writes the combined Excel file (+ map)
├── fire_stations.py     # Selenium scraper
├── hospitals.py         # İBB open data
├── police_stations.py   # OpenStreetMap / Overpass
├── emergency_map.py     # geocoding + Folium map
├── common.py            # shared columns, Excel writer, HTTP helper
├── tests/
└── legacy/              # the original 2022 scripts
```

## History

The first version was written in **2022** as three separate Selenium scripts (see [`legacy/`](legacy)).
In 2026 they were refactored into this project:

- The police source (karakolu.com) no longer exists, so police stations now come from OpenStreetMap.
- Hospital addresses were scraped from Google search results with absolute XPaths. They now come from İBB's official open data, which also includes coordinates.
- Fixed `time.sleep` waits were replaced with explicit waits, and the browser runs headless.
- Each script used to need a pre-existing Excel file. Output files are now created automatically with filters and frozen headers.
- Added a combined runner, an interactive map and unit tests.

## Limitations

- OpenStreetMap data is community-maintained, so some police stations may be missing or have no address or phone number.
- Public Overpass servers are sometimes busy. The scraper retries on several mirrors, but a run can take a few minutes.

## Data licenses

- Hospital data: [İBB Açık Veri Portalı](https://data.ibb.gov.tr)
- Police data: © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright)
- Fire station data: İBB İtfaiye Daire Başkanlığı

## License

[MIT](LICENSE)
