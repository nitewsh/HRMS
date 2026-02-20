pipeline {
    agent any

    stages {

        stage('Checkout Code') {
            steps {
                git branch: 'main',
                    url: 'https://github.com/nitewsh/innodatatics-hr-intelligence.git'
            }
        }

        /* ================= CI SECTION ================= */

        stage('Build Backend Image') {
            steps {
                sh '''
                docker build -t innodatics-backend ./backend
                '''
            }
        }

        stage('Build Frontend Image') {
            steps {
                sh '''
                docker build -t innodatics-frontend ./frontend
                '''
            }
        }

        stage('Smoke Test Backend') {
            steps {
                sh '''
                docker rm -f test-backend || true
                docker run -d --name test-backend -p 8001:8000 innodatics-backend
                sleep 15
                docker ps
                docker rm -f test-backend
                '''
            }
        }

        stage('Smoke Test Frontend') {
            steps {
                sh '''
                docker rm -f test-frontend || true
                docker run -d --name test-frontend -p 3001:80 innodatics-frontend
                sleep 10
                docker ps
                docker rm -f test-frontend
                '''
            }
        }
    }

    post {
        success {
            echo "✅ CI Pipeline Passed Successfully!"
        }
        failure {
            echo "❌ CI Pipeline Failed!"
        }
    }
}