
import os
from pathlib import Path

import pytest
from selenium import webdriver
from dotenv import load_dotenv

from pages.LoginPage import LoginPage
from pages.ProfilePage import ProfilePage

load_dotenv(Path(__file__).resolve().parent / "my_data.env")


def pytest_addoption(parser):
    parser.addoption(
        "--browser",
        action="store",
        default="chrome",
        help="Browser: chrome, edge, firefox"
    )
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="Run the browser without a visible window",
    )


def _create_driver(request):
    browser = request.config.getoption("--browser").lower()
    headless = request.config.getoption("--headless")

    if browser == "chrome":
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")
        driver = webdriver.Chrome(options=options)

    elif browser == "edge":
        options = webdriver.EdgeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")
        driver = webdriver.Edge(options=options)

    elif browser == "firefox":
        options = webdriver.FirefoxOptions()
        if headless:
            options.add_argument("-headless")
        options.add_argument("--width=1920")
        options.add_argument("--height=1080")
        driver = webdriver.Firefox(options=options)

    else:
        raise ValueError(f"Unsupported browser: {browser}")

    return driver

@pytest.fixture
def driver(request):
    driver = _create_driver(request)

    try:
        yield driver
    finally:
        driver.quit()


@pytest.fixture(scope="session")
def naukri_profile(request):
    username = os.environ.get("NAUKRI_USERNAME")
    password = os.environ.get("NAUKRI_PASSWORD")
    if not username or not password:
        pytest.fail(
            "Set NAUKRI_USERNAME and NAUKRI_PASSWORD in my_data.env "
            "or the environment before running live Naukri tests."
        )

    driver = _create_driver(request)
    try:
        LoginPage(driver).login(username, password)
        profile_page = ProfilePage(driver)
        profile_page.open_profile()
        yield profile_page
    finally:
        driver.quit()