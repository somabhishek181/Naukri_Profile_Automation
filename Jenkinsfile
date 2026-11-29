pipeline {
    agent { label 'windows' }

    options {
        disableConcurrentBuilds()
    }
    environment {
        PYTHON = 'C:\\Program Files\\Python313\\python.exe'
    }

    stages {
        stage('Create Python environment') {
            steps {
                bat '''
                    "%PYTHON%" -m venv .venv
                    .venv\\Scripts\\python.exe --version
                '''
            }
        }

        stage('Install dependencies') {
            steps {
                bat '.venv\\Scripts\\python.exe -m pip install -r requirements.txt'
            }
        }

        stage('Run Naukri tests') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'naukri-login',
                        usernameVariable: 'NAUKRI_USERNAME',
                        passwordVariable: 'NAUKRI_PASSWORD'
                    ),
                    file(
                        credentialsId: 'naukri-resume-pdf',
                        variable: 'NAUKRI_RESUME_PATH'
                    )
                ]) {
                    bat '''
                        .venv\\Scripts\\python.exe -m pytest -q tests\\test_resume_upload.py --headless --html=report.html --self-contained-html --junitxml=junit.xml
                    '''
                }
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'junit.xml'
            archiveArtifacts allowEmptyArchive: true, artifacts: 'report.html,junit.xml'
        }
    }
}
