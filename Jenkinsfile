pipeline {
    agent any

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build Backend Image') {
            steps {
                sh 'docker build -t innodatics-backend ./backend'
            }
        }

        stage('Build Frontend Image') {
            steps {
                sh 'docker build -t innodatics-frontend ./frontend'
            }
        }

        stage('Validate Compose') {
            steps {
                sh 'docker compose -f docker-compose.yml config'
            }
        }

        stage('Smoke Test Backend') {
            steps {
                sh '''
                docker compose up -d backend
                sleep 15
                docker ps
                docker compose down
                '''
            }
        }
    }
}
