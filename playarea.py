from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
import time

driver = webdriver.Chrome()
driver.get("https://humanbenchmark.com/tests/chimp")
start = time.perf_counter()
while True:
    try:
        driver.find_element(By.XPATH, '//*[name()="svg" and @width="20px"]').click()
        break
    except WebDriverException:
        pass
print(time.perf_counter() - start)