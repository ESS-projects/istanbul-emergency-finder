from selenium import webdriver
import time
import pandas as pd
import openpyxl
from selenium.webdriver import Keys
from selenium.webdriver.common.by import By

driver = webdriver.Chrome()
dosya_excel= openpyxl.load_workbook("hastaneler.xlsx")
sayfa_excel = dosya_excel.active
hastaneler_excel = pd.read_excel("hastaneler.xlsx")
hastaneler = list(hastaneler_excel["Hastane isimleri"])
driver.get("https://www.google.com/")
satir = 110
for i in hastaneler[109:]:
 satir += 1
 search = driver.find_element(By.CLASS_NAME, "gLFyf")
 search.send_keys(i)
 search.send_keys(Keys.ENTER)
 time.sleep(10)
 try:
  adres = driver.find_element(By.XPATH,
                             "/html/body/div[3]/div/div[13]/div[2]/div[4]/div/div/div[1]/div[1]/div/div/div/div/a/span")
 except:
  try:
   adres = driver.find_element(By.XPATH,'/html/body/div[3]/div/div[13]/div[2]/div[4]/div/div/div[1]/div[2]/div/div/div/div/a/span')
  except:
   try:
    adres = driver.find_element(By.XPATH,"/html/body/div[3]/div/div[12]/div[2]/div/div/div[2]/div/div/div/div[3]/div/div/div/div/div[1]/div/div/div/div[1]/div/div/div/div/a/span")
   except:
    try:
     adres = driver.find_element(By.XPATH, "/html/body/div[3]/div/div[13]/div[2]/div/div/div[2]/div/div/div/div[3]/div/div/div/div/div/div[1]/div/div/div/div[2]/div/div/div/div/a/span")
    except:
     try:
      adres = driver.find_element(By.XPATH, "/html/body/div[2]/div/div[12]/div[2]/div/div/div[2]/div/div/div/div[3]/div/div/div/div/div/div[1]/div/div/div/div[1]/div/div/div/div/a/span")
     except:
      pass
 try:
  print(adres.text)
  sayfa_excel.cell(row=satir, column=2, value=adres.text)
 except:
  pass
 time.sleep(2)
 driver.get("https://www.google.com/")
 dosya_excel.save('hastaneler.xlsx')
