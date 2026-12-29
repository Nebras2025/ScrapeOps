
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

URL = "https://www.scrapethissite.com/"


def scrape_countries():
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    driver = webdriver.Chrome(options=options)
    try:
        wait = WebDriverWait(driver, 10)
        driver.get(URL)

        # home -> Sandbox -> Countries of the World
        wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, "li#nav-sandbox > a"))).click()
        wait.until(EC.element_to_be_clickable(
            (By.LINK_TEXT, "Countries of the World: A Simple Example"))).click()

        cards = wait.until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div.country"))
        )
        fields = {
            "country": "h3.country-name",
            "capital": "span.country-capital",
            "population": "span.country-population",
        }
        return [
            {k: c.find_element(By.CSS_SELECTOR, v).text for k, v in fields.items()}
            for c in cards
        ]
    finally:
        driver.quit()