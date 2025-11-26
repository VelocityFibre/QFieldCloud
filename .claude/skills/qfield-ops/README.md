# QField Operations Agent Skill

This Agent Skill provides comprehensive context for managing the QFieldCloud deployment on Hostinger VPS.

## What This Skill Provides

The QField Operations agent has full context of:

- **Infrastructure**: VPS specs, networking, domains, SSL
- **Application Stack**: Django, nginx, PostgreSQL, MinIO, workers
- **Configuration**: Environment variables, docker-compose files
- **Database**: PostgreSQL + PostGIS schemas, users, operations
- **Storage**: MinIO S3-compatible object storage setup
- **Backups**: Automated Backblaze B2 offsite backups
- **User Management**: QFieldCloud custom Person model
- **Deployment**: Procedures, rollback, health checks
- **Troubleshooting**: Common issues and solutions

## Files in This Skill

- **SKILL.md** - Main agent skill definition with overview and capabilities
- **database-operations.md** - Database queries, user management, backups
- **deployment-procedures.md** - Deployment workflows, rollback, best practices
- **quick-reference.md** - Common commands and quick fixes

## How to Use

Simply activate this skill and ask questions or request help:

```
"Check if all QField services are running"
"Create a new admin user named Sarah"
"Why are file uploads failing?"
"Deploy the updated .env configuration"
"Run a manual database backup"
```

The agent can autonomously:
- Execute SSH commands on the VPS
- Query databases
- Check logs
- Restart services
- Deploy configuration changes
- Create users
- Troubleshoot issues

## Knowledge Base

This skill references the full documentation library:
- `/home/louisdup/VF/vps/hostinger/qfield/claude.md`
- `/home/louisdup/VF/vps/hostinger/qfield/README.md`
- `/home/louisdup/VF/vps/hostinger/qfield/DEPLOY_NOW.md`
- `/home/louisdup/VF/vps/hostinger/qfield/docs/*.md`
- `/home/louisdup/VF/vps/hostinger/qfield/config/.env.production`

## Security

This skill has access to:
- SSH keys for VPS access
- Database credentials
- API tokens
- Backup credentials

**Use only in trusted environments.**

## Created

Built according to Anthropic's Agent Skills specification (2025).
