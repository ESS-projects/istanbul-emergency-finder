import pandas as pd

from common import tr_title
from fire_stations import parse_row
from hospitals import filter_hospitals
from police_stations import parse_elements


def test_tr_title_handles_turkish_letters():
    assert tr_title("ŞİŞLİ") == "Şişli"
    assert tr_title("BAKIRKÖY") == "Bakırköy"
    assert tr_title("istanbul ili") == "İstanbul İli"


def test_fire_row_parsing():
    row = parse_row(["Adalar İtfaiye İstasyonu", "ADALAR", " Maden Mah.\n Kumsal Sk. No:66 ", "0216 382 68 21"])
    assert row["İlçe"] == "Adalar"
    assert row["Adres"] == "Maden Mah. Kumsal Sk. No:66, Adalar/İstanbul"
    assert parse_row(["", "", "", ""]) is None


def test_hospital_filter_keeps_only_hospitals():
    raw = pd.DataFrame(
        {
            "Sağlık Tesisi Adı": ["Şehir Hastanesi", "Merkez Eczanesi"],
            "Alt Kategori": ["Şehir Hastanesi", "Eczane"],
            "İlçe Adı": ["BAŞAKŞEHİR", "FATİH"],
            "ADRES": ["Adres 1", "Adres 2"],
            "Latitude": [41.1, 41.0],
            "Longitude": [28.8, 28.9],
        }
    )
    df = filter_hospitals(raw)
    assert list(df["Ad"]) == ["Şehir Hastanesi"]
    assert df.loc[0, "İlçe"] == "Başakşehir"


def test_police_elements_are_grouped_by_district():
    elements = [
        {"type": "area", "tags": {"name": "Kadıköy"}},
        {"type": "node", "lat": 40.99, "lon": 29.02, "tags": {"name": "Moda Polis Merkezi", "phone": "155"}},
        {"type": "node", "lat": 40.98, "lon": 29.03, "tags": {"name": "Adli Tıp Kurumu"}},
        {"type": "area", "tags": {"name": "Beşiktaş"}},
        {"type": "way", "center": {"lat": 41.04, "lon": 29.0}, "tags": {"name": "İstinye Polis Karakolu"}},
    ]
    df = parse_elements(elements)
    assert len(df) == 2
    assert set(zip(df["Ad"], df["İlçe"])) == {("Moda Polis Merkezi", "Kadıköy"), ("İstinye Polis Karakolu", "Beşiktaş")}
