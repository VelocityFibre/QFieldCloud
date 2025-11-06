# VPS Upload Failure Investigation Report

**Date**: 2025-11-06
**Issue**: Photo uploads (1GB) showing as "failed" on server despite no visible errors during upload

## Executive Summary

The upload failure is caused by **missing persistent storage configuration** on the Railway deployment. QFieldCloud requires either S3-compatible storage or WebDAV storage, but the current configuration uses invalid "filesystem" storage which doesn't exist in QFieldCloud's architecture.

## Root Cause Analysis

### 1. Storage Backend Misconfiguration

**Current Configuration** (`railway.toml` line 36):
```toml
STORAGES = "filesystem"
```

**Problem**: QFieldCloud does NOT support local filesystem storage. It only supports:
- `QfcS3Boto3Storage` - S3-compatible object storage (AWS S3, MinIO, DigitalOcean Spaces, etc.)
- `QfcWebDavStorage` - WebDAV storage

**Evidence**:
- File: `/home/user/QFieldCloud/docker-app/qfieldcloud/filestorage/backend.py`
- Only two storage backends are implemented (lines 34-262)
- No local filesystem backend exists

### 2. Why Uploads Appear to Work But Fail

The upload process goes through multiple stages:

1. **Upload Stage** ✅ - Files are received by the web server (Gunicorn)
   - This succeeds because the HTTP request completes
   - No errors shown to user at this stage

2. **Storage Stage** ❌ - Files need to be saved to persistent storage
   - QFieldCloud tries to use S3Boto3Storage with dummy credentials:
     ```python
     STORAGE_ACCESS_KEY_ID = "dummy-key-for-filesystem-storage"
     STORAGE_SECRET_ACCESS_KEY = "dummy-secret-for-filesystem-storage"
     STORAGE_BUCKET_NAME = "dummy-bucket-for-filesystem-storage"
     ```
   - S3 operations fail because these aren't real credentials
   - Project status is marked as "failed"

3. **Railway Ephemeral Filesystem**
   - Railway containers have ephemeral (temporary) filesystems
   - Any files written to disk are lost when container restarts
   - This makes local filesystem storage impossible on Railway

### 3. Current Storage Configuration

From `settings_utils.py` (lines 46-56), the default storage configuration is:
```python
raw_storages["default"] = {
    "BACKEND": "qfieldcloud.filestorage.backend.QfcS3Boto3Storage",
    "OPTIONS": {
        "access_key": os.environ.get("STORAGE_ACCESS_KEY_ID", "dummy-key-for-filesystem-storage"),
        "secret_key": os.environ.get("STORAGE_SECRET_ACCESS_KEY", "dummy-secret-for-filesystem-storage"),
        "bucket_name": os.environ.get("STORAGE_BUCKET_NAME", "dummy-bucket-for-filesystem-storage"),
        "region_name": os.environ.get("STORAGE_REGION_NAME", "us-east-1"),
        "endpoint_url": os.environ.get("STORAGE_ENDPOINT_URL", ""),
    },
    "QFC_IS_LEGACY": True,
}
```

The dummy values cause all storage operations to fail.

## Recommended Solutions

### Option 1: AWS S3 (Most Common, Reliable)

**Cost**: ~$0.023/GB/month for storage + data transfer costs

**Setup**:
1. Create an AWS S3 bucket
2. Create IAM user with S3 access
3. Update `railway.toml` environment variables:
```toml
STORAGE_ACCESS_KEY_ID = "your-aws-access-key"
STORAGE_SECRET_ACCESS_KEY = "your-aws-secret-key"
STORAGE_BUCKET_NAME = "your-bucket-name"
STORAGE_REGION_NAME = "us-east-1"  # or your region
STORAGE_ENDPOINT_URL = ""  # leave empty for AWS S3
```

**Pros**:
- Highly reliable (99.999999999% durability)
- Scalable
- Fast global access
- Industry standard

**Cons**:
- Additional monthly cost
- Requires AWS account

### Option 2: MinIO (Self-Hosted S3-Compatible)

**Cost**: Free (self-hosted), but requires a server with persistent storage

**Setup**:
1. Deploy MinIO on a VPS with persistent storage
2. Create bucket in MinIO
3. Update `railway.toml`:
```toml
STORAGE_ACCESS_KEY_ID = "your-minio-access-key"
STORAGE_SECRET_ACCESS_KEY = "your-minio-secret-key"
STORAGE_BUCKET_NAME = "qfieldcloud-files"
STORAGE_REGION_NAME = "us-east-1"
STORAGE_ENDPOINT_URL = "https://your-minio-server.com"
```

**Pros**:
- No per-GB storage costs
- Full control over data
- S3-compatible API

**Cons**:
- Need to manage MinIO server
- VPS costs for hosting MinIO
- Need to handle backups yourself

### Option 3: DigitalOcean Spaces

**Cost**: $5/month for 250GB storage + 1TB transfer

**Setup**:
1. Create DigitalOcean Spaces bucket
2. Generate access keys
3. Update `railway.toml`:
```toml
STORAGE_ACCESS_KEY_ID = "your-do-spaces-key"
STORAGE_SECRET_ACCESS_KEY = "your-do-spaces-secret"
STORAGE_BUCKET_NAME = "your-spaces-name"
STORAGE_REGION_NAME = "nyc3"  # or your region
STORAGE_ENDPOINT_URL = "https://nyc3.digitaloceanspaces.com"
```

**Pros**:
- Predictable flat-rate pricing
- Easy to set up
- Good for moderate usage
- S3-compatible

**Cons**:
- $5/month minimum
- Less global presence than AWS

### Option 4: WebDAV Storage

**Cost**: Depends on provider

**Setup**:
1. Set up WebDAV server (Nextcloud, ownCloud, etc.)
2. Update `railway.toml` with JSON configuration:
```toml
STORAGES = '{"default":{"BACKEND":"qfieldcloud.filestorage.backend.QfcWebDavStorage","OPTIONS":{"webdav_url":"https://your-webdav-server.com/remote.php/dav/files/username/qfieldcloud","public_url":"https://your-webdav-server.com/remote.php/dav/files/username/qfieldcloud","basic_auth":"username:password"},"QFC_IS_LEGACY":true}}'
```

**Pros**:
- Can use existing WebDAV infrastructure
- Works with Nextcloud, ownCloud, etc.

**Cons**:
- More complex to set up
- Generally slower than S3
- Less common for this use case

## Immediate Action Required

**Current Status**: 🔴 **All file uploads will fail** until storage is properly configured

**To fix the upload failure**:

1. Choose a storage solution (recommend AWS S3 or DigitalOcean Spaces for simplicity)
2. Set up the storage service
3. Update the environment variables in Railway:
   - Go to Railway dashboard → Your project → Variables
   - Update `STORAGE_ACCESS_KEY_ID`, `STORAGE_SECRET_ACCESS_KEY`, `STORAGE_BUCKET_NAME`, `STORAGE_ENDPOINT_URL`
   - Remove or update `STORAGES` variable (it should not be set to "filesystem")
4. Redeploy the application
5. Test uploads again

## Checking Logs (For Future Debugging)

To check logs on Railway for future issues:

1. **Via Railway Dashboard**:
   - Go to railway.app
   - Select your project
   - Click on the service (web)
   - Click "Logs" tab
   - Filter for errors: search for "error", "exception", "failed"

2. **Via Railway CLI** (if installed):
   ```bash
   railway logs
   ```

3. **Look for these error patterns**:
   - S3 connection errors: `botocore.exceptions.*`
   - Storage errors: `qfieldcloud.filestorage.*`
   - File upload errors: `FileUploadError`, `StorageError`
   - Authentication errors: `NoCredentialsError`, `InvalidAccessKeyId`

## Testing After Fix

After configuring storage, test with a small file first:

1. Upload a small test file (< 1MB)
2. Check project status in QFieldCloud web interface
3. Verify file appears in storage bucket
4. If successful, try larger files
5. For 1GB uploads, ensure adequate timeout settings:
   - Current timeout: 120s (railway.toml line 6)
   - May need to increase for very large uploads

## Cost Estimation for 1GB Photos

Assuming regular photo uploads:

| Storage Solution | Monthly Cost (1GB) | Monthly Cost (100GB) |
|------------------|-------------------|---------------------|
| AWS S3 | ~$0.02 | ~$2.30 |
| DigitalOcean Spaces | $5.00 (flat) | $5.00 (flat up to 250GB) |
| MinIO (self-hosted) | VPS cost only | VPS cost only |
| WebDAV (Nextcloud) | VPS cost only | VPS cost only |

*Note: Costs don't include data transfer charges which vary by usage*

## Additional Notes

1. **Neon PostgreSQL Database**: Currently configured and working correctly (connection string in railway.toml line 25)

2. **Gunicorn Configuration**: Properly configured with:
   - 120s timeout
   - 3 workers
   - 2 threads per worker
   - Should handle uploads well once storage is fixed

3. **No Worker/Celery Setup**: Current deployment doesn't include background workers (Celery)
   - This may cause issues with large file processing
   - Consider adding Redis + Celery workers for production use

## Contact & Support

For Railway-specific issues:
- Railway docs: https://docs.railway.app
- Railway Discord: https://discord.gg/railway

For QFieldCloud-specific issues:
- QFieldCloud docs: https://docs.qfield.org/reference/qfieldcloud/
- GitHub issues: https://github.com/opengisch/qfieldcloud

---

**Investigation completed by**: Claude (AI Assistant)
**Next steps**: Choose storage solution and update configuration
