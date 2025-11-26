#!/bin/bash

# QFieldCloud Deployment Script for Hostinger VPS
# This script deploys QFieldCloud with the updated configuration

set -e  # Exit on any error

VPS_HOST="srv1083126.hstgr.cloud"
VPS_USER="root"
DEPLOY_DIR="/opt/qfieldcloud"

echo "================================================"
echo "QFieldCloud Deployment Script"
echo "================================================"
echo ""
echo "Target VPS: $VPS_HOST"
echo "Deploy Directory: $DEPLOY_DIR"
echo ""

# Step 1: Clone/Update repository on VPS
echo "[Step 1/6] Connecting to VPS and setting up QFieldCloud repository..."
ssh $VPS_USER@$VPS_HOST << 'ENDSSH'
    set -e

    # Create deploy directory if it doesn't exist
    if [ ! -d "/opt/qfieldcloud" ]; then
        echo "Cloning QFieldCloud repository..."
        cd /opt
        git clone https://github.com/VelocityFibre/QFieldCloud.git qfieldcloud
    else
        echo "Updating QFieldCloud repository..."
        cd /opt/qfieldcloud
        git fetch origin
        git pull origin main
    fi

    echo "✓ Repository ready"
ENDSSH

echo ""
echo "[Step 2/6] Copying .env configuration to VPS..."
scp config/.env.production.new $VPS_USER@$VPS_HOST:$DEPLOY_DIR/.env
ssh $VPS_USER@$VPS_HOST "chmod 600 $DEPLOY_DIR/.env"
echo "✓ Configuration copied"

echo ""
echo "[Step 3/6] Installing Docker on VPS (if not already installed)..."
ssh $VPS_USER@$VPS_HOST << 'ENDSSH'
    set -e

    if ! command -v docker &> /dev/null; then
        echo "Installing Docker..."
        apt-get update
        apt-get install -y apt-transport-https ca-certificates curl software-properties-common
        curl -fsSL https://download.docker.com/linux/ubuntu/gpg | apt-key add -
        add-apt-repository "deb [arch=amd64] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable"
        apt-get update
        apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
        systemctl enable docker
        systemctl start docker
    else
        echo "Docker already installed"
    fi

    echo "✓ Docker ready"
ENDSSH

echo ""
echo "[Step 4/6] Deploying QFieldCloud containers..."
ssh $VPS_USER@$VPS_HOST << 'ENDSSH'
    set -e
    cd /opt/qfieldcloud

    # Stop existing containers
    echo "Stopping existing containers..."
    docker compose down || true

    # Pull latest images
    echo "Pulling Docker images..."
    docker compose pull

    # Start containers
    echo "Starting QFieldCloud services..."
    docker compose up -d --build

    echo "✓ Containers started"
ENDSSH

echo ""
echo "[Step 5/6] Running database migrations..."
ssh $VPS_USER@$VPS_HOST << 'ENDSSH'
    set -e
    cd /opt/qfieldcloud

    # Wait for database to be ready
    echo "Waiting for database to be ready..."
    sleep 10

    # Run migrations
    echo "Running database migrations..."
    docker compose exec -T app python manage.py migrate

    # Collect static files
    echo "Collecting static files..."
    docker compose exec -T app python manage.py collectstatic --noinput

    echo "✓ Database migrations complete"
ENDSSH

echo ""
echo "[Step 6/6] Checking deployment status..."
ssh $VPS_USER@$VPS_HOST << 'ENDSSH'
    set -e
    cd /opt/qfieldcloud

    echo ""
    echo "Container Status:"
    docker compose ps

    echo ""
    echo "Recent logs:"
    docker compose logs --tail=20 app
ENDSSH

echo ""
echo "================================================"
echo "✓ Deployment Complete!"
echo "================================================"
echo ""
echo "Next Steps:"
echo "1. Create a superuser account:"
echo "   ssh $VPS_USER@$VPS_HOST"
echo "   cd /opt/qfieldcloud"
echo "   docker compose exec app python manage.py createsuperuser"
echo ""
echo "2. Access QFieldCloud:"
echo "   - Web: https://$VPS_HOST"
echo "   - Admin: https://$VPS_HOST/admin/"
echo "   - MinIO Console: http://$VPS_HOST:8010"
echo ""
echo "3. Test file uploads using the test script:"
echo "   ./test-upload.sh"
echo ""
