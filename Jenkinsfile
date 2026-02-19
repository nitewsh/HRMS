pipeline {
    agent any

    environment {
        COMPOSE_FILE = 'docker-compose.yml'
    }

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
                sh 'docker-compose -f $COMPOSE_FILE config'
            }
        }

        stage('Smoke Test Backend') {
            steps {
                sh '''
                docker-compose -f $COMPOSE_FILE up -d backend
                sleep 20
                docker ps
                docker-compose -f $COMPOSE_FILE down
                '''
            }
        }
    }

    post {
        success {
            echo "✅ Pipeline executed successfully!"
        }
        failure {
            echo "❌ Pipeline failed. Check logs above."
        }
    }
}
