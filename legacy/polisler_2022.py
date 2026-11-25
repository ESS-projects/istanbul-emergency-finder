from selenium import webdriver
import pandas as pd
import time
import openpyxl
from selenium.webdriver import Keys
from selenium.webdriver.common.by import By

#dosya
dosya_excel = openpyxl.load_workbook("polisler.xlsx")
sayfsa_excel = dosya_excel.active


driver = webdriver.Chrome()
driver.get('https://www.karakolu.com/istanbul-karakol-ve-polis-merkezi-amirlikleri')
time.sleep(20)
polisler = driver.find_elements(By.CSS_SELECTOR,"div[class=features-small-item] h5")
adresler = ""
sayilar = 0
adresadi = ""

def polislerad(polis,adresler_il,sayi,adresad):
 for i in range(len(polis)):
    sayfsa_excel.cell(row=int(i+2), column=1, value=polis[i].text)
    adresler_il = driver.find_elements(By.CSS_SELECTOR, "div[class=features-small-item] p")
    adresad = adresler_il[(i*4)+1].text + adresler_il[(i*4)].text
    sayfsa_excel.cell(row=int(i + 2), column=2, value=adresad.replace("Adres : ", "").replace("İl/İlçe : "," "))
    print(adresad.replace("Adres : ", "").replace("İl/İlçe : ",""))
    dosya_excel.save('polisler.xlsx')
polislerad(polisler,adresler,sayilar,adresadi)
