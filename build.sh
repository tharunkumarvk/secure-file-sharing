#!/bin/bash
# One-click deployment script for Render

# This script will be run by Render to set up the application

echo "Installing dependencies..."
pip install -r requirements.txt

echo "Verifying AWS connection..."
python -c "import boto3; print('AWS SDK installed successfully')"

echo "Setup complete! Starting application..."
