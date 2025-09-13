#!/bin/bash

# Set variables
PROJECT_ID="your-gcp-project-id"
SERVICE_NAME="anti-credit-card-fraud-backend"
IMAGE_NAME="gcr.io/$PROJECT_ID/$SERVICE_NAME"
REGION="us-central1"

# Build the Docker image
gcloud builds submit --tag $IMAGE_NAME .

# Deploy to Google Cloud Run
gcloud run deploy $SERVICE_NAME \
  --image $IMAGE_NAME \
  --platform managed \
  --region $REGION \
  --allow-unauthenticated \
  --project $PROJECT_ID

# Output the service URL
echo "Deployed to Cloud Run. Service URL:"
gcloud run services describe $SERVICE_NAME --region $REGION --format "value(status.url)"