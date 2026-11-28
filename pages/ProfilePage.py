from urllib.parse import urlparse

from selenium.webdriver.common.by import By
from selenium.common.exceptions import (
    ElementClickInterceptedException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class ProfilePage:
    PROFILE_URL = "https://www.naukri.com/mnjuser/profile?id=&altresid"
    RESUME_FILE_INPUT = (By.ID, "attachCV")
    KEY_SKILLS_SECTION = (By.ID, "lazyKeySkills")
    KEY_SKILLS_EDIT = (
        By.CSS_SELECTOR,
        '#lazyKeySkills span[role="button"][aria-label="Edit key skills"]',
    )
    KEY_SKILLS_MODAL = (
        By.CSS_SELECTOR,
        "div.lightbox.profileEditDrawer.keySkillsEdit",
    )
    KEY_SKILLS_INPUT = (By.ID, "keySkillSugg")
    KEY_SKILL_SUGGESTIONS = (
        By.CSS_SELECTOR,
        "#sugLst_keySkillSugg li[role='option']",
    )
    KEY_SKILLS_SAVE = (By.ID, "saveKeySkills")
    PROFILE_UPDATE_POPUP = (
        By.CSS_SELECTOR,
        ".profileEditDrawer.profileUpdatedProPlayer",
    )
    PROFILE_UPDATE_SUCCESS = (
        By.CSS_SELECTOR,
        ".profile-updated-container.phase-3",
    )
    PROFILE_UPDATE_CLOSE = (
        By.CSS_SELECTOR,
        "span[role='button'][aria-label='Close']",
    )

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

    def _open_key_skills_editor(self):
        # self._close_profile_updated_popup()

        for attempt in range(2):
            edit_button = self.wait.until(
                lambda driver: self._visible_unobstructed_edit_button(driver),
                "The Key skills edit button is missing or covered by another page element.",
            )
            try:
                edit_button.click()
                break
            except ElementClickInterceptedException:
                if attempt == 1:
                    raise

        return self.wait.until(
            self._visible_key_skills_editor,
            "The Key skills editor did not open.",
        )

    def _visible_key_skills_editor(self, driver):
        for modal in driver.find_elements(*self.KEY_SKILLS_MODAL):
            if not modal.is_displayed():
                continue
            skill_input = modal.find_element(*self.KEY_SKILLS_INPUT)
            if skill_input.is_displayed():
                return modal
        return False

    def _visible_unobstructed_edit_button(self, driver):
        buttons = driver.find_elements(*self.KEY_SKILLS_EDIT)
        if not buttons:
            return False

        button = buttons[0]
        if not button.is_displayed() or not button.is_enabled():
            return False

        driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", button
        )
        buttons = driver.find_elements(*self.KEY_SKILLS_EDIT)
        if not buttons:
            return False

        button = buttons[0]
        if not button.is_displayed() or not button.is_enabled():
            return False

        return button if driver.execute_script(
            """
            const button = arguments[0];
            const rect = button.getBoundingClientRect();
            const target = document.elementFromPoint(
                rect.left + rect.width / 2,
                rect.top + rect.height / 2
            );
            return target === button || button.contains(target);
            """,
            button,
        ) else False

    def _wait_for_key_skills_editor_to_close(self):
        self.wait.until(
            lambda driver: not driver.find_elements(*self.KEY_SKILLS_MODAL)
            or any(
                "flipClose" in (modal.get_attribute("class") or "").split()
                for modal in driver.find_elements(*self.KEY_SKILLS_MODAL)
            ),
            "The Key skills editor did not start closing after Save.",
        )

    def _close_profile_updated_popup(self, wait_for_popup=False):
        if wait_for_popup:
            try:
                popup = WebDriverWait(self.driver, 15).until(
                    self._visible_profile_updated_popup
                )
            except TimeoutException:
                popup = None
        else:
            popup = self._visible_profile_updated_popup(self.driver)

        if popup:
            close_button = self.wait.until(
                lambda _: next(
                    (
                        button
                        for button in popup.find_elements(
                            *self.PROFILE_UPDATE_CLOSE
                        )
                        if button.is_displayed() and button.is_enabled()
                    ),
                    False,
                ),
                "The profile-updated popup is open, but its close button is unavailable.",
            )
            self.wait.until(
                lambda _: self._is_unobstructed(close_button),
                "The profile-updated popup close button is covered.",
            )
            close_button.click()
            self.wait.until(
                EC.invisibility_of_element_located(self.PROFILE_UPDATE_POPUP),
                "The profile-updated popup did not close.",
            )

    def _visible_profile_updated_popup(self, driver):
        return next(
            (
                popup
                for popup in driver.find_elements(*self.PROFILE_UPDATE_POPUP)
                if popup.is_displayed()
            ),
            False,
        )

    def _is_unobstructed(self, element):
        return self.driver.execute_script(
            """
            const element = arguments[0];
            const rect = element.getBoundingClientRect();
            const target = document.elementFromPoint(
                rect.left + rect.width / 2,
                rect.top + rect.height / 2
            );
            return target === element || element.contains(target);
            """,
            element,
        )

    def _save_key_skills(self, modal):
        modal.find_element(*self.KEY_SKILLS_SAVE).click()
        self._wait_for_key_skills_editor_to_close()
        # self._close_profile_updated_popup(wait_for_popup=True)
        self.driver.refresh()
        self.wait.until(
            EC.presence_of_element_located(self.KEY_SKILLS_SECTION),
            "The profile did not reload after saving key skills.",
        )

    def _find_skill_suggestion(self, driver, skill):
        for element in driver.find_elements(*self.KEY_SKILL_SUGGESTIONS):
            try:
                if (
                    element.text.strip().casefold() == skill.casefold()
                    and element.is_displayed()
                    and element.is_enabled()
                ):
                    return element
            except StaleElementReferenceException:
                continue
        return False

    def update_key_skills(self, skill):
        modal = self._open_key_skills_editor()
        skill_chip = next(
            (
                chip
                for chip in modal.find_elements(
                    By.CSS_SELECTOR, ".chipsContainer > .chip"
                )
                if (chip.get_attribute("title") or chip.text).strip().casefold()
                == skill.casefold()
            ),
            None,
        )
        if skill_chip is not None:
            skill_chip.find_element(By.CSS_SELECTOR, "a.close").click()
            self._save_key_skills(modal)
            self.wait.until(
                lambda driver: skill.casefold()
                not in driver.find_element(*self.KEY_SKILLS_SECTION).text.casefold(),
                f"Skill {skill!r} was not removed from the profile.",
            )
            modal = self._open_key_skills_editor()

        modal.find_element(*self.KEY_SKILLS_INPUT).send_keys(skill)

        suggestion = self.wait.until(
            lambda driver: self._find_skill_suggestion(driver, skill),
            f"Naukri did not suggest the skill {skill!r}.",
        )
        try:
            suggestion.click()
        except StaleElementReferenceException:
            self.wait.until(
                lambda driver: self._click_skill_suggestion(driver, skill),
                f"Could not select the skill suggestion {skill!r}.",
            )

        self._save_key_skills(modal)
        return self.wait.until(
            lambda driver: skill.casefold()
            in driver.find_element(*self.KEY_SKILLS_SECTION).text.casefold(),
            f"Skill {skill!r} was not visible in the profile after saving.",
        )

    def _click_skill_suggestion(self, driver, skill):
        suggestion = self._find_skill_suggestion(driver, skill)
        if not suggestion:
            return False
        try:
            suggestion.click()
            return True
        except StaleElementReferenceException:
            return False