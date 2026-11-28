from unittest.mock import Mock, call

import pytest
from selenium.webdriver.common.by import By
from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
)

from pages.LoginPage import LoginPage
from pages.ProfilePage import ProfilePage


def test_login_waits_until_naukri_leaves_login_page():
    driver = Mock()
    driver.current_url = "https://www.naukri.com/mnjuser/homepage"
    page = LoginPage(driver)
    username_field = Mock()
    password_field = Mock()
    login_button = Mock()
    page.wait = Mock()
    page.wait.until.side_effect = [
        username_field,
        password_field,
        login_button,
        True,
    ]

    page.login("user", "password")

    username_field.send_keys.assert_called_once_with("user")
    password_field.send_keys.assert_called_once_with("password")
    login_button.click.assert_called_once_with()
    assert page.wait.until.call_count == 4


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


def test_update_key_skills_removes_then_adds_skill():
    driver = Mock()
    page = ProfilePage(driver)
    existing_chip = Mock()
    existing_chip.get_attribute.return_value = "Automation Testing"
    remove_control = Mock()
    existing_chip.find_element.return_value = remove_control
    suggested_skill = Mock()
    suggested_skill.text = "Automation Testing"
    suggested_skill.is_displayed.return_value = True
    suggested_skill.is_enabled.return_value = True
    skill_input = Mock()
    remove_modal = Mock()
    add_modal = Mock()
    remove_modal.find_elements.return_value = [existing_chip]
    add_modal.find_elements.return_value = [suggested_skill]
    add_modal.find_element.return_value = skill_input
    page._open_key_skills_editor = Mock(
        side_effect=[remove_modal, add_modal]
    )
    page._save_key_skills = Mock()
    page.wait = Mock()
    page.wait.until.side_effect = [True, suggested_skill, True]

    assert page.update_key_skills("Automation Testing") is True

    assert remove_control.click.call_count == 1
    assert page._save_key_skills.call_args_list == [
        call(remove_modal),
        call(add_modal),
    ]
    page._open_key_skills_editor.assert_has_calls([(), ()])
    skill_input.send_keys.assert_called_once_with("Automation Testing")
    suggested_skill.click.assert_called_once_with()


def test_update_key_skills_adds_directly_when_skill_is_absent():
    driver = Mock()
    page = ProfilePage(driver)
    modal = Mock()
    suggested_skill = Mock()
    suggested_skill.text = "Automation Testing"
    suggested_skill.is_displayed.return_value = True
    suggested_skill.is_enabled.return_value = True
    skill_input = Mock()
    modal.find_elements.side_effect = [
        [],
        [suggested_skill],
    ]
    modal.find_element.return_value = skill_input
    page._open_key_skills_editor = Mock(return_value=modal)
    page._save_key_skills = Mock()
    page.wait = Mock()
    page.wait.until.side_effect = [suggested_skill, True]

    assert page.update_key_skills("Automation Testing") is True

    page._open_key_skills_editor.assert_called_once_with()
    page._save_key_skills.assert_called_once_with(modal)
    skill_input.send_keys.assert_called_once_with("Automation Testing")
    suggested_skill.click.assert_called_once_with()


def test_skill_suggestion_lookup_skips_stale_results():
    class StaleSuggestion:
        @property
        def text(self):
            raise StaleElementReferenceException()

    driver = Mock()
    suggestion = Mock()
    suggestion.text = "Automation Testing"
    suggestion.is_displayed.return_value = True
    suggestion.is_enabled.return_value = True
    driver.find_elements.return_value = [StaleSuggestion(), suggestion]

    page = ProfilePage(driver)

    assert page._find_skill_suggestion(driver, "Automation Testing") is suggestion


def test_edit_button_is_looked_up_again_after_scrolling():
    driver = Mock()
    before_scroll = Mock()
    after_scroll = Mock()
    driver.find_elements.side_effect = [[before_scroll], [after_scroll]]
    driver.execute_script.side_effect = [None, True]

    page = ProfilePage(driver)

    assert page._visible_unobstructed_edit_button(driver) is after_scroll
    driver.execute_script.assert_any_call(
        "arguments[0].scrollIntoView({block: 'center'});", before_scroll
    )
    assert driver.find_elements.call_count == 2


def test_key_skills_editor_waits_for_visible_input_instead_of_animation_classes():
    driver = Mock()
    modal = Mock()
    skill_input = Mock()
    modal.is_displayed.return_value = True
    modal.get_attribute.return_value = "lightbox keySkillsEdit"
    modal.find_element.return_value = skill_input
    skill_input.is_displayed.return_value = True
    driver.find_elements.return_value = [modal]

    assert ProfilePage(driver)._visible_key_skills_editor(driver) is modal


def test_key_skills_editor_is_not_ready_while_input_is_hidden():
    driver = Mock()
    modal = Mock()
    skill_input = Mock()
    modal.is_displayed.return_value = True
    modal.find_element.return_value = skill_input
    skill_input.is_displayed.return_value = False
    driver.find_elements.return_value = [modal]

    assert ProfilePage(driver)._visible_key_skills_editor(driver) is False


def test_save_key_skills_refreshes_profile_without_closing_popup():
    driver = Mock()
    page = ProfilePage(driver)
    modal = Mock()
    save_button = Mock()
    modal.find_element.return_value = save_button
    page._wait_for_key_skills_editor_to_close = Mock()
    page.wait = Mock()

    page._save_key_skills(modal)

    save_button.click.assert_called_once_with()
    page._wait_for_key_skills_editor_to_close.assert_called_once_with()
    driver.refresh.assert_called_once_with()
    page.wait.until.assert_called_once()
