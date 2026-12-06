
pipeline {
    agent any

    options {
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
        timestamps()
    }

    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
        DOCKER_IMAGE = 'armando1317/tp4'
        CONTAINER_NAME = 'tp4-api'
        IMAGE_TAG = "${BUILD_NUMBER}"
        APP_PORT = '80'
        CONTAINER_PORT = '8000'
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Tests pytest') {
            steps {
                sh '''
                    docker run --rm \
                        --user "$(id -u):$(id -g)" \
                        -e HOME=/tmp \
                        -v "$WORKSPACE:/app" \
                        -w /app \
                        python:3.12-slim \
                        sh -c "pip install --user -r requirements.txt pytest httpx && python -m pytest -v"
                '''
            }
        }

        stage('Build Docker') {
            steps {
                sh '''
                    docker build \
                        -t "$DOCKER_IMAGE:$IMAGE_TAG" .
                '''
            }
        }

        stage('Push Docker Hub') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-credentials',
                        usernameVariable: 'DOCKER_USERNAME',
                        passwordVariable: 'DOCKER_TOKEN'
                    )
                ]) {
                    sh '''
                        set +x

                        export DOCKER_CONFIG="$(mktemp -d)"
                        trap 'rm -rf "$DOCKER_CONFIG"' EXIT

                        printf '%s' "$DOCKER_TOKEN" | docker login \
                            -u "$DOCKER_USERNAME" \
                            --password-stdin

                        docker push "$DOCKER_IMAGE:$IMAGE_TAG"

                        docker logout
                    '''
                }
            }
        }

        stage('Deploy and Smoke Test') {
            steps {
                sh '''
                    BACKUP="${CONTAINER_NAME}-backup-${BUILD_NUMBER}"

                    smoke_test() {
                        for i in $(seq 1 15); do
                            if curl -fsS --max-time 3 \
                                http://localhost:$APP_PORT/openapi.json \
                                > /dev/null; then
                                return 0
                            fi
                            sleep 2
                        done
                        return 1
                    }

                    # Sauvegarder le conteneur actuel
                    if docker container inspect "$CONTAINER_NAME" \
                        > /dev/null 2>&1; then

                        docker stop "$CONTAINER_NAME"
                        docker rename "$CONTAINER_NAME" "$BACKUP"
                    fi

                    # Déployer et vérifier la nouvelle version
                    if docker run -d \
                        --name "$CONTAINER_NAME" \
                        --restart unless-stopped \
                        -p "$APP_PORT:$CONTAINER_PORT" \
                        "$DOCKER_IMAGE:$IMAGE_TAG" \
                        && smoke_test; then

                        echo "Deploiement reussi"

                        if docker container inspect "$BACKUP" \
                            > /dev/null 2>&1; then
                            docker rm "$BACKUP"
                        fi

                    else
                        echo "Echec du deploiement : rollback"

                        docker logs "$CONTAINER_NAME" || true
                        docker rm -f "$CONTAINER_NAME" || true

                        if docker container inspect "$BACKUP" \
                            > /dev/null 2>&1; then

                            docker rename "$BACKUP" "$CONTAINER_NAME"
                            docker start "$CONTAINER_NAME"

                            if smoke_test; then
                                echo "Rollback reussi"
                            else
                                echo "Echec du rollback"
                            fi

                        else
                            echo "Aucune version precedente disponible"
                        fi

                        exit 1
                    fi
                '''
            }
        }
    }

    post {
        success {
            echo 'Pipeline CI/CD termine avec succes !'
        }

        failure {
            echo 'Pipeline en echec. Consultez les logs Jenkins.'
        }

        always {
            echo "Numero du build : ${BUILD_NUMBER}"
        }
    }
}
