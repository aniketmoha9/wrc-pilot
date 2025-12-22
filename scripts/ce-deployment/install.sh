#!/bin/bash

# -------------------------------------------------------------
# IBM Code Engine Deployment Script
# Creates virtual environment and runs deployment logic
# -------------------------------------------------------------

VENV_DIR=".venv"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR" || {
  echo "Error: Unable to change into the script directory"
  exit 1
}

# Get Docker host from current context and 
# export it so Python's docker.from_env() works
HOST=$(docker context inspect | jq -r '.[0].Endpoints.docker.Host')

if [[ -z "$HOST" || "$HOST" == "null" ]]; then
    echo "Error: Could not determine Docker Host from context."
    exit 1
fi

export DOCKER_HOST="$HOST"
echo "DOCKER_HOST set to $DOCKER_HOST"

# Check for Python
if ! command -v python3 &>/dev/null; then
  echo "Error: Python 3 is not installed. Please install it before running this script."
  exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "$VENV_DIR" ]; then
  echo "🔧 Creating virtual environment in $VENV_DIR..."
  python3 -m venv "$VENV_DIR"
  source "$VENV_DIR/bin/activate"
  pip install -r requirements.txt
fi