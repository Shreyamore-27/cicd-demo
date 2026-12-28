
pipeline {
    agent any

    environment {
        AWS_REGION = 'ap-south-1'
        AWS_ACCOUNT_ID = '143784554360'
        ECR_REPOSITORY = 'student-app'
        ECR_REGISTRY = "${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"
        IMAGE_TAG = "${BUILD_NUMBER}"
        IMAGE_URI = "${ECR_REGISTRY}/${ECR_REPOSITORY}:${IMAGE_TAG}"
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        
stage('Install Dependencies and Test') {
    steps {
        sh '''
            tar -czf - --exclude=.git -C "$WORKSPACE" . |
            docker run --rm -i python:3.13-slim sh -c '
                mkdir -p /app &&
                tar -xzf - -C /app &&
                cd /app &&
                pip install -r requirements.txt pytest==8.3.5 &&
               python -m pytest tests/test_app.py -v
            '
        '''
    }
}

        stage('Docker Build') {
            steps {
                sh '''
                    docker build -t "$IMAGE_URI" .
                '''
            }
        }

        stage('Push to Amazon ECR') {
            steps {
                withCredentials([[
                    $class: 'AmazonWebServicesCredentialsBinding',
                    credentialsId: 'aws-ecr-credentials'
                ]]) {
                    sh '''
                        aws ecr get-login-password --region "$AWS_REGION" |
                        docker login --username AWS --password-stdin "$ECR_REGISTRY"

                        docker push "$IMAGE_URI"
                    '''
                }
            }
        }
    }

    post {
        success {
            echo 'SUCCESS: Application tested, Docker image built and pushed to Amazon ECR.'
        }

        failure {
            echo 'FAILURE: Jenkins pipeline failed. Check the console output.'
        }

        always {
            echo 'Jenkins pipeline execution completed.'
        }
    }
}
