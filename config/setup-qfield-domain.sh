#!/bin/bash

# Setup script for qfield.fibreflow.app on Hostinger VPS
# Run this script on the VPS as root: bash setup-qfield-domain.sh

set -e

echo "=========================================="
echo "QField Domain Setup: qfield.fibreflow.app"
echo "=========================================="
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "Error: Please run as root (use sudo)"
    exit 1
fi

echo "Step 1: Installing nginx..."
apt update
apt install -y nginx

echo ""
echo "Step 2: Installing certbot for SSL..."
apt install -y certbot python3-certbot-nginx

echo ""
echo "Step 3: Creating nginx configuration..."
cat > /etc/nginx/sites-available/qfield.fibreflow.app << 'EOF'
server {
    listen 80;
    listen [::]:80;
    server_name qfield.fibreflow.app;

    # Allow certbot to verify domain
    location /.well-known/acme-challenge/ {
        root /var/www/html;
    }

    # Redirect HTTP to HTTPS (will be enabled after SSL is configured)
    location / {
        proxy_pass http://localhost:8011;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
EOF

echo ""
echo "Step 4: Enabling nginx site..."
ln -sf /etc/nginx/sites-available/qfield.fibreflow.app /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

echo ""
echo "Step 5: Testing nginx configuration..."
nginx -t

echo ""
echo "Step 6: Restarting nginx..."
systemctl restart nginx
systemctl enable nginx

echo ""
echo "Step 7: Obtaining SSL certificate..."
echo "NOTE: Make sure DNS is already pointing to this server before proceeding!"
read -p "Press Enter to continue with SSL certificate setup, or Ctrl+C to exit..."

certbot --nginx -d qfield.fibreflow.app --non-interactive --agree-tos --email admin@fibreflow.app --redirect

echo ""
echo "Step 8: Updating QFieldCloud configuration..."
cd /opt/qfieldcloud

# Backup current .env file
cp .env .env.backup.$(date +%Y%m%d_%H%M%S)

# Update or add QFIELDCLOUD_HOST
if grep -q "^QFIELDCLOUD_HOST=" .env; then
    sed -i 's|^QFIELDCLOUD_HOST=.*|QFIELDCLOUD_HOST=qfield.fibreflow.app|' .env
else
    echo "QFIELDCLOUD_HOST=qfield.fibreflow.app" >> .env
fi

# Update or add QFIELDCLOUD_PROTOCOL
if grep -q "^QFIELDCLOUD_PROTOCOL=" .env; then
    sed -i 's|^QFIELDCLOUD_PROTOCOL=.*|QFIELDCLOUD_PROTOCOL=https|' .env
else
    echo "QFIELDCLOUD_PROTOCOL=https" >> .env
fi

echo ""
echo "Step 9: Restarting QFieldCloud services..."
docker compose restart

echo ""
echo "=========================================="
echo "✅ Setup Complete!"
echo "=========================================="
echo ""
echo "QFieldCloud is now accessible at:"
echo "  https://qfield.fibreflow.app"
echo ""
echo "Admin panel:"
echo "  https://qfield.fibreflow.app/admin/"
echo ""
echo "Old URL (still works):"
echo "  https://srv1083126.hstgr.cloud"
echo ""
echo "Update your QField mobile apps and QGIS with:"
echo "  Server: https://qfield.fibreflow.app"
echo ""
echo "Configuration backup saved to:"
echo "  /opt/qfieldcloud/.env.backup.*"
echo ""
