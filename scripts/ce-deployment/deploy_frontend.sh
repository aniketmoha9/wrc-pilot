#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source $SCRIPT_DIR/install.sh

# Activate virtual environment
source "$SCRIPT_DIR/$VENV_DIR/bin/activate"
source "$SCRIPT_DIR/.env"

# Confirm setup
echo "✅ Environment ready."
echo "🚀 Deploying..."

FRONTEND_PATH=$SCRIPT_DIR/../../frontend

ENDPOINT=$(python $SCRIPT_DIR/src/deploy.py application-info \
 --api-key ${API_KEY}\
 --project-id ${PROJ_ID}\
 --cloud-account-id ${CLOUD_ID}\
 --registry-host ${REGISTRY_HOST}\
 --registry-namespace ${REGISTRY_NAMESPACE}\
 --registry-resource-group ${REGISTRY_RESOURCE_GROUP}\
 --application-name ${REGISTRY_NAMESPACE}-backend\
 --details "endpoint")

eval $ENDPOINT
 
python $SCRIPT_DIR/src/deploy.py image-build \
 --api-key ${API_KEY}\
 --project-id ${PROJ_ID}\
 --cloud-account-id ${CLOUD_ID}\
 --registry-host ${REGISTRY_HOST}\
 --registry-namespace ${REGISTRY_NAMESPACE}\
 --registry-resource-group ${REGISTRY_RESOURCE_GROUP}\
 --path ${FRONTEND_PATH} \
 --name ${REGISTRY_NAMESPACE}-frontend\
 --tag latest\
 --build-args "{\"VITE_API_URL\": \"${endpoint}\"}"

python $SCRIPT_DIR/src/deploy.py image-push \
 --api-key ${API_KEY}\
 --project-id ${PROJ_ID}\
 --cloud-account-id ${CLOUD_ID}\
 --registry-host ${REGISTRY_HOST}\
 --registry-namespace ${REGISTRY_NAMESPACE}\
 --registry-resource-group ${REGISTRY_RESOURCE_GROUP}\
 --name ${REGISTRY_NAMESPACE}-frontend\
 --tag latest\

python $SCRIPT_DIR/src/deploy.py application-deploy\
 --api-key ${API_KEY}\
 --project-id ${PROJ_ID}\
 --cloud-account-id ${CLOUD_ID}\
 --registry-host ${REGISTRY_HOST}\
 --registry-namespace ${REGISTRY_NAMESPACE}\
 --registry-resource-group ${REGISTRY_RESOURCE_GROUP}\
 --application-name ${REGISTRY_NAMESPACE}-frontend\
 --image-name ${REGISTRY_NAMESPACE}-frontend\
 --tag latest \
 --port ${FRONTEND_PORT}
