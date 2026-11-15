from urllib.parse import urlparse

from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class ProfilePage:
    PROFILE_URL = "https://www.naukri.com/mnjuser/profile?id=&altresid"
    RESUME_FILE_INPUT = (By.ID, "attachCV")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 60)

    def open_profile(self):
        self.driver.get(self.PROFILE_URL)
        try:
            self.wait.until(
                lambda driver: urlparse(driver.current_url).path.rstrip("/")
                == "/mnjuser/profile"
            )
        except TimeoutException as exc:
            current_url = self.driver.current_url
            current_path = urlparse(current_url).path.casefold()
            if "login" in current_path or "nlogin" in current_path:
                reason = (
                    "Naukri redirected to its login page. Check the credentials "
                    "and complete any OTP or CAPTCHA challenge."
                )
            else:
                reason = (
                    "Naukri did not open the profile page. The profile URL or "
                    "site navigation may have changed."
                )
            raise TimeoutException(
                f"{reason} Current URL: {current_url}"
            ) from exc

    def upload_resume(self, resume_path):
        resume_path = resume_path.expanduser().resolve()
        if not resume_path.is_file():
            raise FileNotFoundError(f"Resume file does not exist: {resume_path}")

        resume_input = self.wait.until(
            EC.presence_of_element_located(self.RESUME_FILE_INPUT),
            "Could not find Naukri's resume file input (#attachCV). "
            f"Current URL: {self.driver.current_url}",
        )
        resume_input.send_keys(str(resume_path))

    def resume_filename_is_visible(self, filename):
        return bool(
            self.wait.until(
                lambda driver: filename.casefold()
                in driver.find_element(By.TAG_NAME, "body").text.casefold(),
                f"Resume filename {filename!r} did not appear on the profile page.",
            )
        )
