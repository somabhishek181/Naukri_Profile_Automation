## Naukri resume upload test

The Selenium/Pytest test signs in to your Naukri account, opens the profile page,
uploads a resume, and checks that its filename is visible on the profile page.
The resume must be available as a local file; download it or use its local
Google Drive sync path before running the test.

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

Do not put account credentials in source files or commit them. If Naukri
requests an OTP or CAPTCHA, complete it manually in the browser window. The
test sends the resume's absolute path directly to Naukri's resume file input;
it does not automate the native file chooser. The file must be accessible on
the machine running Selenium. In CI, provide a runner-local file path instead
of a path from your personal computer. The site may change its controls over
time; update the page-object locators if that happens.
