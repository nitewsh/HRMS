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

        stage('Smoke Test Backend') {
            steps {
                sh '''
                docker run -d --name backend-test -p 8000:8000 innodatics-backend
                sleep 20
                docker ps
                docker stop backend-test
                docker rm backend-test
                '''
            }
        }
    }

    post {
        success {
            echo "Pipeline executed successfully!"
        }
        failure {
            echo "Pipeline failed. Check logs."
        }
    }
}
