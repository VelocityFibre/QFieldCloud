# Database Operations Reference

## Database Configuration

### Main Database (qfieldcloud_db)
- **Type**: PostgreSQL 13 + PostGIS 3.1
- **Container**: db
- **Port**: 5432 (internal), 5433 (external)
- **User**: qfieldcloud_db_admin
- **Password**: See /home/louisdup/VF/vps/hostinger/qfield/config/.env.production
- **Database**: qfieldcloud_db
- **SSL Mode**: prefer

### Geo Database (qfieldcloud_geodb)
- **Type**: PostgreSQL 13 + PostGIS 3.1
- **Container**: geodb
- **Port**: 5432 (internal only)
- **User**: qfieldcloud_geodb_admin
- **Password**: See /home/louisdup/VF/vps/hostinger/qfield/config/.env.production
- **Database**: qfieldcloud_geodb
- **Purpose**: User project spatial data storage

## Common Database Operations

### Connect to Main Database
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud
docker compose exec db psql -U qfieldcloud_db_admin -d qfieldcloud_db
```

### Connect to Geo Database
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud
docker compose exec geodb psql -U qfieldcloud_geodb_admin -d qfieldcloud_geodb
```

### Run Django Shell
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud
docker compose exec app python manage.py shell
```

### Run Migrations
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud
docker compose exec app python manage.py migrate
```

### Create Migration
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud
docker compose exec app python manage.py makemigrations
```

### Check Migration Status
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud
docker compose exec app python manage.py showmigrations
```

## User Management via Django

### Create Superuser
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud
docker compose exec app python manage.py shell << 'PYEOF'
from qfieldcloud.core.models import Person

# Create user
user = Person.objects.create(
    username='username',
    email='user@example.com',
    first_name='First',
    last_name='Last'
)
user.set_password('password')
user.is_staff = True
user.is_superuser = True
user.save()
print(f"User {user.username} created successfully!")
PYEOF
```

### Reset User Password
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud
docker compose exec app python manage.py shell << 'PYEOF'
from qfieldcloud.core.models import Person

user = Person.objects.get(username='username')
user.set_password('new_password')
user.save()
print(f"Password updated for {user.username}")
PYEOF
```

### List All Users
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud
docker compose exec app python manage.py shell << 'PYEOF'
from qfieldcloud.core.models import Person

users = Person.objects.all()
for user in users:
    print(f"{user.username} - {user.email} - Staff: {user.is_staff} - Super: {user.is_superuser}")
PYEOF
```

### Delete User
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud
docker compose exec app python manage.py shell << 'PYEOF'
from qfieldcloud.core.models import Person

user = Person.objects.get(username='username')
user.delete()
print(f"User deleted")
PYEOF
```

## Database Backup & Restore

### Manual Database Backup (Main DB)
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud
docker compose exec db pg_dump -U qfieldcloud_db_admin qfieldcloud_db | gzip > backups/qfieldcloud_db_$(date +%Y%m%d_%H%M%S).sql.gz
```

### Manual Database Backup (Geodb)
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud
docker compose exec geodb pg_dump -U qfieldcloud_geodb_admin qfieldcloud_geodb | gzip > backups/qfieldcloud_geodb_$(date +%Y%m%d_%H%M%S).sql.gz
```

### Restore Database from Backup
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud

# Stop app to prevent connections
docker compose stop app worker_wrapper

# Restore
gunzip < backups/backup_file.sql.gz | docker compose exec -T db psql -U qfieldcloud_db_admin -d qfieldcloud_db

# Restart services
docker compose start app worker_wrapper
```

## Database Queries

### Check Database Size
```sql
-- Connect to db first, then run:
SELECT pg_size_pretty(pg_database_size('qfieldcloud_db'));
```

### List All Tables
```sql
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
ORDER BY table_name;
```

### Check Active Connections
```sql
SELECT count(*)
FROM pg_stat_activity
WHERE datname = 'qfieldcloud_db';
```

### List Django Migrations
```sql
SELECT app, name, applied
FROM django_migrations
ORDER BY applied DESC
LIMIT 20;
```

## PostGIS Operations

### Check PostGIS Version
```sql
SELECT PostGIS_version();
```

### List Spatial Tables
```sql
SELECT f_table_name, f_geometry_column, type, srid
FROM geometry_columns;
```

### Check Spatial Reference Systems
```sql
SELECT srid, auth_name, srtext
FROM spatial_ref_sys
WHERE srid IN (4326, 3857);
```

## Performance & Monitoring

### Check Table Sizes
```sql
SELECT
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
LIMIT 20;
```

### Monitor Long-Running Queries
```sql
SELECT
    pid,
    now() - pg_stat_activity.query_start AS duration,
    query,
    state
FROM pg_stat_activity
WHERE (now() - pg_stat_activity.query_start) > interval '5 minutes'
AND state != 'idle';
```

### Check Database Locks
```sql
SELECT
    locktype,
    database,
    relation::regclass,
    mode,
    granted
FROM pg_locks
WHERE NOT granted;
```

## Troubleshooting

### Cannot Connect to Database
1. Check if container is running:
   ```bash
   docker compose ps db
   ```

2. Check database logs:
   ```bash
   docker compose logs db
   ```

3. Test connection from app container:
   ```bash
   docker compose exec app python manage.py dbshell
   ```

4. Verify credentials in .env file

### Database Performance Issues
1. Check active connections and long queries (see queries above)
2. Review slow query log in container logs
3. Check disk space: `df -h`
4. Consider VACUUM ANALYZE for table optimization

### Migration Failures
1. Check migration status: `python manage.py showmigrations`
2. Review migration files for conflicts
3. Check database locks
4. Attempt fake migration if needed: `python manage.py migrate --fake app_name`
5. Review app logs during migration

## Important Notes

- **Custom Person Model**: QFieldCloud uses `qfieldcloud.core.models.Person` instead of Django's default User model
- **Subscription Auto-Creation**: Creating a user automatically creates associated subscription
- **PostGIS Required**: Both databases have PostGIS extension for spatial data
- **Connection Pooling**: Django handles connection pooling, no manual config needed
- **Backup Automation**: Daily backups run via /opt/qfieldcloud/backup.sh at 2 AM UTC
- **SSL Mode**: Set to 'prefer' - uses SSL if available, falls back to unencrypted
