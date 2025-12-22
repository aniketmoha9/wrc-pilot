### In order to create the actual .env copy and execute the following command:
### op inject -i .env.tpl -o .env

PROJECT_NAME="IBM WRC"

# Backend
BACKEND_CORS_ORIGINS="op://IBM-WRC/.env_backend/BACKEND_CORS_ORIGINS"
SECRET_KEY="op://IBM-WRC/.env_backend/SECRET_KEY"
FIRST_SUPERUSER="op://IBM-WRC/.env_backend/FIRST_SUPERUSER"
FIRST_SUPERUSER_PASSWORD="op://IBM-WRC/.env_backend/FIRST_SUPERUSER_PASSWORD"
SIGNUP_ACCESS_PASSWORD="op://IBM-WRC/.env_backend/SIGNUP_ACCESS_PASSWORD"

# Postgres
POSTGRES_SERVER="op://IBM-WRC/.env_backend/POSTGRES_SERVER"
POSTGRES_PORT="op://IBM-WRC/.env_backend/POSTGRES_PORT"
POSTGRES_DB="op://IBM-WRC/.env_backend/POSTGRES_DB"
POSTGRES_USER="op://IBM-WRC/.env_backend/POSTGRES_USER"
POSTGRES_PASSWORD="op://IBM-WRC/.env_backend/POSTGRES_PASSWORD"