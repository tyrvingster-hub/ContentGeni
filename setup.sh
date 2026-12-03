# !/bin/bash

# Define essential variables for Google Cloud setup
# Replace this with your Google Cloud project ID
PROJECT_ID="contentgeni-515718"

# Replace with a descriptive name for the service account to be created
SERVICE_ACCOUNT_NAME="content-geni-service"

# Construct the service account email using the project ID and service account name
SERVICE_ACCOUNT_EMAIL="${SERVICE_ACCOUNT_NAME}@${PROJECT_ID}.iam.gserviceaccount.com"

# Replace with your Gmail address (required for managing project permissions)
USER_EMAIL="tyrvingster@gmail.com"

# File path where the service account's JSON key will be saved
KEY_FILE_PATH="./key.json"

# Name for the Google Cloud Storage bucket, using the project ID for uniqueness
BUCKET_NAME="${PROJECT_ID}-bucket"

# Google Cloud Storage bucket URL format, prefixed with "gs://"
BUCKET_URL="gs://${BUCKET_NAME}"

# Specify the Google Cloud region where the bucket will be created
REGION="us-central1"

# Define a list of APIs required for the project; each API will be enabled later
APIS=(
    "aiplatform.googleapis.com"            # AI Platform API
    "analyticshub.googleapis.com"          # Analytics Hub API
    "apigateway.googleapis.com"            # API Gateway
    "artifactregistry.googleapis.com"      # Artifact Registry API
    "autoscaling.googleapis.com"           # Autoscaling API
    "bigquery.googleapis.com"              # BigQuery API
    "bigqueryconnection.googleapis.com"    # BigQuery Connection API
    "bigquerydatapolicy.googleapis.com"    # BigQuery Data Policy API
    "bigquerymigration.googleapis.com"     # BigQuery Migration API
    "bigqueryreservation.googleapis.com"   # BigQuery Reservation API
    "bigquerystorage.googleapis.com"       # BigQuery Storage API
    "cloudapis.googleapis.com"             # General Cloud APIs
    "cloudresourcemanager.googleapis.com"  # Cloud Resource Manager API
    "cloudtrace.googleapis.com"            # Cloud Trace API
    "compute.googleapis.com"               # Compute Engine API
    "container.googleapis.com"             # Kubernetes Engine API
    "containerfilesystem.googleapis.com"   # Container File System API
    "containerregistry.googleapis.com"     # Container Registry API
    "dataform.googleapis.com"              # Dataform API
    "dataplex.googleapis.com"              # Dataplex API
    "datastore.googleapis.com"             # Datastore API
    "dns.googleapis.com"                   # Cloud DNS API
    "gkebackup.googleapis.com"             # Kubernetes Backup API
    "iam.googleapis.com"                   # Identity and Access Management API
    "iamcredentials.googleapis.com"        # IAM Credentials API
    "logging.googleapis.com"               # Cloud Logging API
    "monitoring.googleapis.com"            # Cloud Monitoring API
    "networkconnectivity.googleapis.com"   # Network Connectivity API
    "oslogin.googleapis.com"               # OS Login API
    "privilegedaccessmanager.googleapis.com"  # Privileged Access Manager API
    "pubsub.googleapis.com"                # Pub/Sub API
    "run.googleapis.com"                   # Cloud Run API
    "secretmanager.googleapis.com"         # Secret Manager API
    "servicemanagement.googleapis.com"     # Service Management API
    "serviceusage.googleapis.com"          # Service Usage API
    "sql-component.googleapis.com"         # Cloud SQL Component API
    "storage-api.googleapis.com"           # Cloud Storage API
    "storage-component.googleapis.com"     # Cloud Storage Component API
    "storage.googleapis.com"               # Cloud Storage API
    "texttospeech.googleapis.com"          # Text-to-Speech API
)

# Notify the user that the setup process is starting
echo "Starting Google Cloud setup in Cloud Shell..."

# Set the active project for Google Cloud commands
echo "Setting the active project to: $PROJECT_ID"
gcloud config set project $PROJECT_ID

# Create a new service account with the specified name
echo "Creating service account: $SERVICE_ACCOUNT_NAME"
gcloud iam service-accounts create $SERVICE_ACCOUNT_NAME \
    --description="Service account for project operations" \
    --display-name="Service Account for Cloud Setup"

# Define roles to be assigned to the service account
# These roles provide necessary permissions for the service account to operate
ROLES=(
    "roles/pubsub.serviceAgent"           # Permissions for Pub/Sub
    "roles/run.serviceAgent"              # Permissions for Cloud Run
    "roles/compute.serviceAgent"          # Permissions for Compute Engine
    "roles/editor"                        # Full editing capabilities for the project
    "roles/container.serviceAgent"        # Permissions for Kubernetes Engine
    "roles/owner"                         # Project ownership rights
    "roles/iam.serviceAccountUser"        # Allows service account impersonation
    "roles/aiplatform.serviceAgent"       # Permissions for AI Platform
    "roles/storage.admin"                 # Full access to manage storage
)

# Assign each role to the service account
for ROLE in "${ROLES[@]}"; do
    echo "Granting role $ROLE to $SERVICE_ACCOUNT_EMAIL"
    gcloud projects add-iam-policy-binding $PROJECT_ID \
        --member="serviceAccount:$SERVICE_ACCOUNT_EMAIL" \
        --role="$ROLE"
done

# Grant your personal Gmail account permission to manage API services
echo "Granting Service Usage Admin role to your email: $USER_EMAIL"
gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="user:$USER_EMAIL" \
    --role="roles/serviceusage.serviceUsageAdmin"

# Enable the listed APIs for the project
echo "Enabling required Google Cloud APIs..."
for API in "${APIS[@]}"; do
    echo "Enabling API: $API"
    gcloud services enable "$API"
done

# Create a JSON key for the service account and save it to the specified path
echo "Creating a key for the service account and saving to: $KEY_FILE_PATH"
gcloud iam service-accounts keys create $KEY_FILE_PATH \
    --iam-account=$SERVICE_ACCOUNT_EMAIL

# Optional: Set an environment variable to point to the key file
echo "Setting GOOGLE_APPLICATION_CREDENTIALS to point to the key file..."
export GOOGLE_APPLICATION_CREDENTIALS=$KEY_FILE_PATH

# Create a Google Cloud Storage bucket in the specified region
echo "Creating Cloud Storage bucket: $BUCKET_NAME in region: $REGION"
gcloud storage buckets create $BUCKET_URL \
    --project=$PROJECT_ID \
    --location=$REGION \
    --uniform-bucket-level-access

# Grant the service account permission to access and manage the bucket
echo "Granting the service account access to the bucket..."
gcloud storage buckets add-iam-policy-binding $BUCKET_URL \
    --member="serviceAccount:$SERVICE_ACCOUNT_EMAIL" \
    --role="roles/storage.objectAdmin"

# Allow public access to the bucket for viewing its contents
gcloud storage buckets add-iam-policy-binding $BUCKET_URL \
    --member="allUsers" \
    --role="roles/storage.objectViewer"

# Set CORS (Cross-Origin Resource Sharing) policy for the bucket using a JSON file
echo "Setting CORS policy for the bucket using cors.json..."
gsutil cors set cors.json $BUCKET_URL

# Notify the user that the bucket setup is complete and provide key file details
echo "Bucket $BUCKET_NAME created successfully. Setup is complete!"
echo "Service account key saved at: $KEY_FILE_PATH"