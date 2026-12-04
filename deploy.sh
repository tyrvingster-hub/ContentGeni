#!/bin/bash
set -e
# Define variables for deployment
# VERSION: Specify the version tag for the Docker image (e.g., "v1.0")
VERSION="v1.0"

# PROJECT_ID: Set your Google Cloud project ID
PROJECT_ID="contentgeni-515718"

# SERVICE_ACCOUNT_NAME: Specify the name of the service account that will be used
SERVICE_ACCOUNT_NAME="content-geni-service"

# SERVICE_ACCOUNT_EMAIL: Construct the service account email using the project ID and service account name
SERVICE_ACCOUNT_EMAIL="${SERVICE_ACCOUNT_NAME}@${PROJECT_ID}.iam.gserviceaccount.com"

# IMAGE_PATH: Define the full path for the Docker image in Google Container Registry (GCR)
# This combines the GCR URL, project ID, service account name, and version
IMAGE_PATH="gcr.io/${PROJECT_ID}/${SERVICE_ACCOUNT_NAME}:${VERSION}"

# REGION: Specify the Google Cloud region where the service will be deployed (e.g., "us-central1")
REGION="us-central1"

# Delete the existing Google Cloud Run service if it exists
# - Deletes the service to ensure a fresh deployment
# - `--region`: Specifies the region of the service
# - `--platform=managed`: Indicates a fully managed Cloud Run service
# - `--quiet`: Suppresses confirmation prompts
gcloud run services delete $SERVICE_ACCOUNT_NAME \
    --region=$REGION \
    --platform=managed \
    --quiet

# Build the Docker image using the Dockerfile in the current directory
# - `-t`: Tags the image with the specified IMAGE_PATH
# This step creates a container image that can be pushed to a registry and deployed.
docker build -t $IMAGE_PATH .

# Push the newly built Docker image to Google Container Registry (GCR)
# - GCR serves as a storage location for container images in Google Cloud
# - This makes the image available for deployment in Cloud Run
docker push $IMAGE_PATH

# Deploy the container image to Google Cloud Run
# - `gcloud run deploy`: Command to deploy a new or updated service to Cloud Run
# - `--image`: Specifies the container image to use for the service
# - `--region`: Specifies the region for deployment
# - `--platform=managed`: Indicates that the service is fully managed by Google Cloud
# - `--allow-unauthenticated`: Allows public access to the service
# - `--service-account`: Specifies the service account to associate with the deployment
# - `--memory`: Allocates 2 GiB of memory for the service
# - `--cpu`: Allocates 2 CPU cores for the service
# - `--max-instances`: Sets the maximum number of instances (e.g., 5) to handle high traffic
# - `--min-instances`: Keeps at least 1 instance running at all times for reduced cold start latency
# - `--concurrency`: Limits each instance to handle only 1 request at a time
gcloud run deploy $SERVICE_ACCOUNT_NAME \
    --image=$IMAGE_PATH \
    --region=$REGION \
    --platform=managed \
    --allow-unauthenticated \
    --service-account=$SERVICE_ACCOUNT_EMAIL \
    --memory=2Gi \
    --cpu=2 \
    --max-instances=5 \
    --min-instances=1 \
    --concurrency=1