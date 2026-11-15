from unittest.mock import Mock

import pytest
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException

from pages.ProfilePage import ProfilePage


def test_open_profile_rejects_login_redirect_containing_profile_url():
    driver = Mock()
    driver.current_url = (
        "https://www.naukri.com/nlogin/login"
        "?URL=//www.naukri.com/mnjuser/profile?id=&altresid"
    )
    page = ProfilePage(driver)

    def timeout_if_not_profile(condition):
        assert condition(driver) is False
        raise TimeoutException()

    page.wait = Mock()
    page.wait.until.side_effect = timeout_if_not_profile

    with pytest.raises(TimeoutException, match="redirected to its login page"):
        page.open_profile()

    driver.get.assert_called_once_with(page.PROFILE_URL)


def test_upload_resume_sends_path_to_naukri_resume_input_without_opening_dialog(
    tmp_path,
):
    resume_path = tmp_path / "resume.pdf"
    resume_path.write_text("test resume")

    driver = Mock()
    resume_input = Mock()
    driver.find_element.return_value = resume_input

    page = ProfilePage(driver)
    page.wait = Mock()
    page.wait.until.side_effect = lambda condition, message=None: condition(
        driver
    )
    page.upload_resume(resume_path)

    assert page.RESUME_FILE_INPUT == (By.ID, "attachCV")
    driver.find_element.assert_called_once_with(By.ID, "attachCV")
    resume_input.send_keys.assert_called_once_with(str(resume_path.resolve()))
