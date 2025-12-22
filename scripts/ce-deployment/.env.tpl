### In order to create the actual .env copy and execute the following command:
### op inject -i .env.tpl -o .env

API_KEY="op://IBM-WRC/.env_deployment/API_KEY"
PROJ_ID="op://IBM-WRC/.env_deployment/PROJ_ID"
CLOUD_ID="op://IBM-WRC/.env_deployment/CLOUD_ID"
REGISTRY_HOST="op://IBM-WRC/.env_deployment/REGISTRY_HOST"
REGISTRY_RESOURCE_GROUP="op://IBM-WRC/.env_deployment/REGISTRY_RESOURCE_GROUP"

# image/application will be named REGISTRY_NAMESPACE-<frontend/backend>
REGISTRY_NAMESPACE=wrc-dx-pilot

BACKEND_PORT=8000
FRONTEND_PORT=8080