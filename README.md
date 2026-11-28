## Naukri profile tests

The live Selenium/Pytest tests sign in to Naukri once per pytest run, open the
profile page, and reuse that browser session for each test. The tests upload a
resume and remove/re-add the `Automation Testing` key skill. The resume must be
available as a local file; download it or use its local Google Drive sync path
before running the upload test.

Install the dependencies into your virtual environment:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Create a `my_data.env` file in the repository root with your account details
and the full path to a local resume:

```dotenv
NAUKRI_USERNAME=your_username
NAUKRI_PASSWORD=your_password
NAUKRI_RESUME_PATH=E:/path/to/resume.pdf
```

The test loads `my_data.env` automatically. Existing environment variables take
precedence over values in the file. `my_data.env` is excluded from Git. Run the
test from the repository root:

```powershell
.\venv\Scripts\python.exe -m pytest -q tests\test_resume_upload.py
```

Both live cases are in `tests/test_resume_upload.py`. Run only the key-skills
test (no resume path is needed):

```powershell
.\venv\Scripts\python.exe -m pytest -q -m key_skills
```

Run only the resume upload test:

```powershell
.\venv\Scripts\python.exe -m pytest -q -m resume_upload
```

Run both live profile tests in one browser session with:

```powershell
.\venv\Scripts\python.exe -m pytest -q tests\test_resume_upload.py
```

The key-skills test modifies your live profile. Run it only when you intend to
remove and then re-add `Automation Testing`.

Do not put account credentials in source files or commit them. If Naukri
requests an OTP or CAPTCHA, complete it manually in the browser window. The
test sends the resume's absolute path directly to Naukri's resume file input;
it does not automate the native file chooser. The file must be accessible on
the machine running Selenium. In CI, provide a runner-local file path instead
of a path from your personal computer. The site may change its controls over
time; update the page-object locators if that happens.

## Run the tests in Jenkins

The repository includes a `Jenkinsfile` for a Windows Jenkins agent. The agent
needs Python 3, Google Chrome, and outbound internet access so Selenium Manager
can obtain a matching Chrome driver. Change the `windows` agent label in the
Jenkinsfile if your Windows node uses a different label.

1. Make sure Jenkins has the Pipeline, Git, Credentials Binding, and JUnit
   plugins installed.
2. In Jenkins, create a **Username with password** credential with ID
   `naukri-login` for the Naukri account used by these tests.
3. Create a **Secret file** credential with ID `naukri-resume-pdf` containing
   the PDF to upload.
4. Create a Pipeline job pointing at this repository and its `Jenkinsfile`.
   Select **Pipeline script from SCM**, choose Git, enter the repository URL
   and branch, and set the script path to `Jenkinsfile`.
5. Run the job. The pipeline creates a Python virtual environment, installs
   `requirements.txt`, and runs both tests in headless Chrome:

   ```text
   python -m pytest -q tests\test_resume_upload.py --headless
   ```

Jenkins publishes the JUnit results from `junit.xml` and archives the
self-contained `report.html` after each run. Concurrent builds are disabled
because both tests update the same live Naukri account. Headless CI cannot
complete an interactive OTP or CAPTCHA challenge; do not configure bypasses.
These tests make real profile changes: one uploads the configured resume, and
the other removes and re-adds `Automation Testing`.
