import os
from pathlib import Path

import pytest
from dotenv import load_dotenv

from pages.LoginPage import LoginPage
from pages.ProfilePage import ProfilePage

load_dotenv(Path(__file__).resolve().parents[1] / "my_data.env")


def _required_environment_variable(name):
    value = os.environ.get(name)
    if not value:
        pytest.fail(
            f"Set {name} in the repository's my_data.env file or environment "
            "before running this test."
        )
    return value


def test_naukri_resume_upload(driver):
    username = _required_environment_variable("NAUKRI_USERNAME")
    password = _required_environment_variable("NAUKRI_PASSWORD")
    resume_path = Path(
        _required_environment_variable("NAUKRI_RESUME_PATH")
    ).expanduser()

    if not resume_path.is_file():
        pytest.fail(f"Resume file does not exist: {resume_path}")

    LoginPage(driver).login(username, password)

    profile_page = ProfilePage(driver)
    profile_page.open_profile()
    profile_page.upload_resume(resume_path)

    assert profile_page.resume_filename_is_visible(resume_path.name), (
        f"Resume filename {resume_path.name!r} did not appear on the profile page."
    )
