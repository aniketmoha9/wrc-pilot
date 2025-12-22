#!/bin/bash
set -e

./ce-deployment/deploy_backend.sh
./ce-deployment/deploy_frontend.sh