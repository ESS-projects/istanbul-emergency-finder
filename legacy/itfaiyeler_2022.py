from selenium import webdriver
import pandas as pd
import time
import openpyxl
from selenium.webdriver import Keys
from selenium.webdriver.common.by import By

#dosya
dosya_excel = openpyxl.load_workbook("itfaiyeler.xlsx")
sayfa_excel = dosya_excel.active


driver = webdriver.Chrome()
driver.get("https://itfaiye.ibb.gov.tr/tr/istasyonlar.html")
time.sleep(10)
itfaiyeler = driver.find_elements(By.CSS_SELECTOR, "tr td")
print(len(itfaiyeler))
for i in range(int(len(itfaiyeler)/4)):
    sayfa_excel.cell(row= i+2, column= 1, value= itfaiyeler[i*4].text)
    sayfa_excel.cell(row= i+2, column= 2, value = itfaiyeler[(i*4)+1].text + " " +itfaiyeler[(i*4)+2].text + "/Istanbul")
    print(itfaiyeler[(i*4)+1].text + " " +itfaiyeler[(i*4)+2].text + "/Istanbul")
    dosya_excel.save("itfaiyeler.xlsx")
