### In order to create the actual .env copy and execute the following command:
### op inject -i .env.local.tpl -o .env.local

PROJECT_NAME="IBM WRC"

# Backend
BACKEND_CORS_ORIGINS="op://IBM-WRC/.env_backend/BACKEND_CORS_ORIGINS"
SECRET_KEY="op://IBM-WRC/.env_backend/SECRET_KEY"
FIRST_SUPERUSER="op://IBM-WRC/.env_backend/FIRST_SUPERUSER"
FIRST_SUPERUSER_PASSWORD="op://IBM-WRC/.env_backend/FIRST_SUPERUSER_PASSWORD"
SIGNUP_ACCESS_PASSWORD="op://IBM-WRC/.env_backend/SIGNUP_ACCESS_PASSWORD"

# Postgres
POSTGRES_SERVER=db
POSTGRES_PORT=5432
POSTGRES_DB=app
POSTGRES_USER=postgres
POSTGRES_PASSWORD=changethis
