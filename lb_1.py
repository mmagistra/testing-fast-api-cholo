from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time

driver = webdriver.Firefox()

driver.get("https://www.rambler.ru")

search_box = driver.find_element(By.NAME, "query")

search_box.send_keys("Метелягин Михаил Александрович")

search_box.send_keys(Keys.RETURN)

time.sleep(20000)

driver.quit()