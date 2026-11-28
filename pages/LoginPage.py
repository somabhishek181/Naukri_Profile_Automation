from urllib.parse import urlparse

from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class LoginPage:
    URL = "https://www.naukri.com/nlogin/login"

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 60)

    def login(self, username, password):
        self.driver.get(self.URL)

        username_field = self.wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, "input[placeholder='Enter Email ID / Username']")
            )
        )
        password_field = self.wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, "input[placeholder='Enter Password']")
            )
        )

        username_field.send_keys(username)
        password_field.send_keys(password)
        self.wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//button[normalize-space()='Login']")
            )
        ).click()
        try:
            self.wait.until(
                lambda driver: urlparse(driver.current_url).path.casefold()
                not in ("/nlogin", "/nlogin/login"),
                "Login did not complete. Check credentials and complete any "
                "OTP or CAPTCHA challenge.",
            )
        except TimeoutException as exc:
            raise TimeoutException(
                "Naukri login did not complete. Check credentials and complete "
                f"any OTP or CAPTCHA challenge. Current URL: {self.driver.current_url}"
            ) from exc