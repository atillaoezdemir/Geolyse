#!/bin/bash

set -e

echo "Starting deployment..."

if [ -f ".env" ]; then
  set -a
  source .env
  set +a
else
  echo ".env file not found!"
  exit 1
fi

: "${APP_NAME:?Missing APP_NAME}"
: "${IMAGE_NAME:?Missing IMAGE_NAME}"
: "${PORT:?Missing PORT}"

echo "Deploying $APP_NAME..."

echo "Pulling image: $IMAGE_NAME"
docker pull $IMAGE_NAME || true

echo "Stopping old container..."
if [ "$(docker ps -aq -f name=$APP_NAME)" ]; then
  docker stop $APP_NAME || true
  docker rm $APP_NAME || true
fi

echo "Starting new container..."

docker run -d \
  --name $APP_NAME \
  -p $PORT:8000 \
  --env-file .env \
  --restart unless-stopped \
  --health-cmd="curl -f http://localhost:8000/health || exit 1" \
  --health-interval=30s \
  --health-timeout=5s \
  --health-retries=3 \
  $IMAGE_NAME

echo "Deployment finished!"
echo "Service: http://localhost:$PORT"
echo "Logs: docker logs -f $APP_NAME"