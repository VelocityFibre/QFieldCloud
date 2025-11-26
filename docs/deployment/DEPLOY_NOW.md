# Deploy Updated QFieldCloud Configuration

## Prerequisites
- SSH access to srv1083126.hstgr.cloud
- QFieldCloud already running at /opt/qfieldcloud

## Deployment Steps

### Step 1: Connect to VPS
```bash
ssh root@srv1083126.hstgr.cloud
```

### Step 2: Navigate to QFieldCloud directory
```bash
cd /opt/qfieldcloud
```

### Step 3: Backup current .env file
```bash
cp .env .env.backup-$(date +%Y%m%d-%H%M%S)
```

### Step 4: Check current docker-compose files
```bash
echo "Current COMPOSE_FILE setting:"
grep COMPOSE_FILE .env || echo "Not set in .env"
ls -la docker-compose*.yml
```

### Step 5: Stop current containers
```bash
docker compose down
```

### Step 6: Update .env file

Create/update the .env file with this content:

```bash
cat > .env << 'EOF'
# Production Configuration
DEBUG=0
ENVIRONMENT=production

QFIELDCLOUD_HOST=srv1083126.hstgr.cloud
DJANGO_SETTINGS_MODULE=qfieldcloud.settings
DJANGO_ALLOWED_HOSTS="srv1083126.hstgr.cloud 72.61.166.168"

# UPDATED: New secure keys
SECRET_KEY=4ROrahOH-BQbyXDNIFJq1GnoIAsEUFneHNnCVO3COZ9C0UiyLW4fP93Zevsa-IbtKhc
SALT_KEY=Q5I8CSJiqnux5eUEubh3jnqPMgqm24tQUHZh-HH9-VM

######################
# Certificate settings
######################

QFIELDCLOUD_TLS_CERT="/etc/nginx/certs/${QFIELDCLOUD_HOST}.pem"
QFIELDCLOUD_TLS_KEY="/etc/nginx/certs/${QFIELDCLOUD_HOST}-key.pem"
QFIELDCLOUD_TLS_DHPARAMS="/etc/nginx/dhparams/ssl-dhparams.pem"

LETSENCRYPT_EMAIL="admin@velocityfibre.co.za"
LETSENCRYPT_RSA_KEY_SIZE=4096
LETSENCRYPT_STAGING=0

##################
# Storage settings - THIS IS THE KEY FIX!
##################

STORAGES='{
    "default": {
        "BACKEND": "qfieldcloud.filestorage.backend.QfcS3Boto3Storage",
        "OPTIONS": {
            "access_key": "minioadmin",
            "secret_key": "lNG17L1YRHOmDvmTy9GLUg",
            "bucket_name": "qfieldcloud-prod",
            "region_name": "",
            "endpoint_url": "http://172.17.0.1:8009"
        },
        "QFC_IS_LEGACY": false
    }
}'

MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=lNG17L1YRHOmDvmTy9GLUg
MINIO_API_PORT=8009
MINIO_BROWSER_PORT=8010

WEB_HTTP_PORT=80
WEB_HTTPS_PORT=443
NGINX_ERROR_LOG_LEVEL=warn

###################
# Database settings
###################

POSTGRES_USER=qfieldcloud_db_admin
POSTGRES_PASSWORD=3wvIXP-epi2dOM6X_T4myiSVQoSyJlfH
POSTGRES_DB=qfieldcloud_db
POSTGRES_HOST=db
POSTGRES_PORT=5432
POSTGRES_SSLMODE=prefer
HOST_POSTGRES_PORT=5433

POSTGIS_IMAGE_VERSION=13-3.1-alpine

SENTRY_DSN=
SENTRY_SAMPLE_RATE=1
SENTRY_RELEASE=prod

MEMCACHED_PORT=11211

LOG_DIRECTORY=/var/log/qfieldcloud
TMP_DIRECTORY=/tmp

###################
# Geodb settings
###################

GEODB_HOST=geodb
GEODB_PORT=5432
GEODB_USER=qfieldcloud_geodb_admin
GEODB_PASSWORD=14d8ff239176c114fb0dcb8da4510d53c5c7e5f782331eb4
GEODB_DB=qfieldcloud_geodb
HOST_GEODB_PORT=5432

#########################
# Authentication settings
#########################

QFIELDCLOUD_PASSWORD_LOGIN_IS_ENABLED=1
SOCIALACCOUNT_PROVIDERS='{}'
ACCOUNT_EMAIL_VERIFICATION=optional

EMAIL_HOST=smtp4dev
EMAIL_USE_TLS=False
EMAIL_USE_SSL=False
EMAIL_PORT=25
EMAIL_HOST_USER=user
EMAIL_HOST_PASSWORD=password
DEFAULT_FROM_EMAIL="qfieldcloud@velocityfibre.co.za"

QFIELDCLOUD_ADMIN_URI=admin/
QFIELDCLOUD_WORKER_QFIELDCLOUD_URL=http://app:8000/api/v1/
QFIELDCLOUD_WORKER_REPLICAS=2
QFIELDCLOUD_SUBSCRIPTION_MODEL=subscription.Subscription
QFIELDCLOUD_ACCOUNT_ADAPTER=qfieldcloud.core.adapters.AccountAdapterSignUpOpen
QFIELDCLOUD_AUTH_TOKEN_EXPIRATION_HOURS=720
QFIELDCLOUD_USE_I18N=1
QFIELDCLOUD_DEFAULT_LANGUAGE="en"
QFIELDCLOUD_DEFAULT_TIME_ZONE="Africa/Johannesburg"

GUNICORN_TIMEOUT_S=300
GUNICORN_MAX_REQUESTS=1000
GUNICORN_WORKERS=4
GUNICORN_THREADS=4

COMPOSE_PROJECT_NAME=qfieldcloud
COMPOSE_FILE=docker-compose.yml:docker-compose.override.standalone.yml:docker-compose.override.prod.yml
COMPOSE_PATH_SEPARATOR=:
EOF
```

### Step 7: Pull latest images and start services
```bash
# Pull latest images
docker compose pull

# Start all services (including MinIO)
docker compose up -d --build
```

### Step 8: Wait for services to start
```bash
echo "Waiting 15 seconds for services to initialize..."
sleep 15
```

### Step 9: Check container status
```bash
docker compose ps
```

You should see these containers running:
- app (Django application)
- worker (Background workers)
- db (PostgreSQL database)
- geodb (PostGIS database)
- nginx (Web server)
- memcached (Cache)
- **minio (S3-compatible storage) - THIS IS THE KEY!**

### Step 10: Initialize MinIO bucket
```bash
# Check if MinIO is running
docker compose logs minio | tail -20

# The bucket should be auto-created, but verify:
docker compose exec app python manage.py shell << 'PYEOF'
from django.core.files.storage import default_storage
print(f"Storage backend: {default_storage.__class__.__name__}")
print(f"Storage location: {getattr(default_storage, 'location', 'S3')}")
PYEOF
```

### Step 11: Run migrations (if needed)
```bash
docker compose exec app python manage.py migrate
```

### Step 12: Verify deployment
```bash
# Check app logs
docker compose logs app | tail -50

# Check MinIO logs
docker compose logs minio | tail -20

# Verify MinIO is accessible
curl -I http://172.17.0.1:8009/minio/health/live
```

### Step 13: Access MinIO Console (Optional but recommended)
```bash
echo "MinIO Console: http://srv1083126.hstgr.cloud:8010"
echo "Username: minioadmin"
echo "Password: lNG17L1YRHOmDvmTy9GLUg"
```

## Verification

### Test file upload
1. Go to https://srv1083126.hstgr.cloud
2. Login to your account
3. Upload a photo to a project
4. **Check project status - it should NOT be "failed"**
5. Check MinIO console - file should appear in `qfieldcloud-prod` bucket

### If upload still fails, check:
```bash
# Check app logs during upload
docker compose logs -f app

# Check MinIO connectivity from app container
docker compose exec app curl http://172.17.0.1:8009/minio/health/live

# Check MinIO logs
docker compose logs minio
```

## Rollback (if needed)
```bash
cd /opt/qfieldcloud
docker compose down
cp .env.backup-XXXXXX .env  # Use your backup filename
docker compose up -d
```

## Quick Status Check
```bash
# One command to check everything
docker compose ps && echo "---" && docker compose logs app | tail -10 && echo "---" && docker compose logs minio | tail -10
```
