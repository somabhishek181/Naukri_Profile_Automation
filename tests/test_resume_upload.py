import os
from pathlib import Path

import pytest


def _required_environment_variable(name):
    value = os.environ.get(name)
    if not value:
        pytest.fail(
            f"Set {name} in the repository's my_data.env file or environment "
            "before running this test."
        )
    return value


@pytest.mark.resume_upload
def test_naukri_resume_upload(naukri_profile):
    resume_path = Path(
        _required_environment_variable("NAUKRI_RESUME_PATH")
    ).expanduser()

    if not resume_path.is_file():
        pytest.fail(f"Resume file does not exist: {resume_path}")

    naukri_profile.upload_resume(resume_path)

    assert naukri_profile.resume_filename_is_visible(resume_path.name), (
        f"Resume filename {resume_path.name!r} did not appear on the profile page."
    )


@pytest.mark.key_skills
def test_naukri_key_skills_update(naukri_profile):
    assert naukri_profile.update_key_skills("Automation Testing"), (
        "'Automation Testing' was not visible in the profile after saving."
    )
