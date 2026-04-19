#!/bin/bash

set -e

# LOAD ENV

if [ -f .env ]; then
  export $(grep -v '^#' .env | xargs)
else
  echo " .env file not found!"
  exit 1
fi

echo " Deploying $APP_NAME..."

# CHECK REQUIRED VARS
: "${APP_NAME:?Missing APP_NAME}"
: "${IMAGE_NAME:?Missing IMAGE_NAME}"
: "${PORT:?Missing PORT}"

# PULL IMAGE
echo "Pulling image: $IMAGE_NAME"
docker pull $IMAGE_NAME || true

# STOP OLD CONTAINER
echo " Stopping old container..."
docker stop $APP_NAME || true
docker rm $APP_NAME || true

# START NEW CONTAINER
echo " Starting new container..."

docker run -d \
  --name $APP_NAME \
  -p $PORT:8000 \
  --env-file .env \
  --restart unless-stopped \
  $IMAGE_NAME

echo "Deployment finished!"
echo "http://localhost:$PORT"