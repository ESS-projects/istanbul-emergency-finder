import argparse

import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from common import save_excel, to_frame, tr_title

URL = "https://itfaiye.ibb.gov.tr/tr/istasyonlar.html"


def make_driver(headless: bool = True) -> webdriver.Chrome:
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1280,900")
    return webdriver.Chrome(options=options)


def parse_row(cells: list[str]) -> dict | None:
    cells = [" ".join(c.split()) for c in cells]
    if len(cells) < 4 or not cells[0]:
        return None
    name, district, address, phone = cells[:4]
    return {
        "Ad": name,
        "Tür": "İtfaiye",
        "İlçe": tr_title(district),
        "Adres": f"{address}, {tr_title(district)}/İstanbul",
        "Telefon": phone,
        "Enlem": None,
        "Boylam": None,
        "Kaynak": "İBB İtfaiye Daire Başkanlığı",
    }


def scrape(headless: bool = True) -> pd.DataFrame:
    driver = make_driver(headless)
    try:
        driver.get(URL)
        WebDriverWait(driver, 30).until(EC.presence_of_element_located((By.CSS_SELECTOR, "table tbody tr td")))
        rows = []
        for tr in driver.find_elements(By.CSS_SELECTOR, "table tbody tr"):
            cells = [td.get_attribute("textContent") for td in tr.find_elements(By.TAG_NAME, "td")]
            row = parse_row(cells)
            if row:
                rows.append(row)
    finally:
        driver.quit()
    return to_frame(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="İstanbul itfaiye istasyonlarını Excel'e kaydeder.")
    parser.add_argument("--show-browser", action="store_true", help="Chrome penceresini görünür aç")
    args = parser.parse_args()

    df = scrape(headless=not args.show_browser)
    path = save_excel({"İtfaiye": df}, "itfaiye_istasyonlari.xlsx")
    print(f"{len(df)} itfaiye istasyonu -> {path}")
