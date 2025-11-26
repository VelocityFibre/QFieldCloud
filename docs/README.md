# QField VPS Documentation Index

**Complete documentation for QFieldCloud deployment and custom sync modules**

---

## 📚 Quick Links

| **Category** | **Description** | **Location** |
|-------------|-----------------|--------------|
| **Getting Started** | Main setup guide | [/README.md](../README.md) |
| **Claude Instructions** | AI assistant guidance | [/CLAUDE.md](../CLAUDE.md) |
| **Error Reference** | Historical issues + fixes | [ERROR_LOG.md](ERROR_LOG.md) |
| **Troubleshooting** | Common problems | [TROUBLESHOOTING.md](TROUBLESHOOTING.md) |

---

## 📁 Documentation Structure

### `/docs/database/`
**Database schema, queries, and connection guides**

- `QFIELDCLOUD_DATABASE_SCHEMA.md` - Complete schema reference with data model
- `USEFUL_DB_QUERIES.sql` - 40+ ready-to-use SQL queries
- `DATABASE_SCHEMA_VISUAL.txt` - ASCII diagram of table relationships
- `QUICK_REFERENCE.md` - Database connection commands
- `PRODUCTION_DATABASE_INFO.md` - Production credentials and access
- `DATABASE_ANALYSIS_SUMMARY.md` - Analysis of database structure
- `DATABASE_DOCUMENTATION_INDEX.md` - Database docs index

### `/docs/deployment/`
**Deployment guides and recovery procedures**

- `DEPLOYMENT_SUMMARY.md` - Overview of deployment architecture
- `DEPLOY_NOW.md` - Quick deployment checklist
- `EMERGENCY_RECOVERY.md` - Disaster recovery procedures
- `FIREWALL_CONFIGURATION_GUIDE.md` - UFW firewall setup
- `QFIELD_SYNC_UI_DEPLOYED.md` - OES Sync deployment notes
- `README.md` - Deployment docs index

### `/docs/oes-sync/`
**OES Sync Module documentation**

- `OES_SYNC_MODULE_README.md` - Complete OES sync documentation
- `QUICK_START_OES_SYNC.md` - Quick start guide
- `MODULE_OVERVIEW.md` - Architecture overview
- `OES_AUTO_LAYER_CONFIG.md` - Layer configuration guide
- `OES_SYNC_AUTOMATION_README.md` - Automation details
- `OES_SYNC_VERSION_HISTORY.md` - Version changelog
- `README.md` - OES docs index

### `/docs/poles-sync/`
**Poles Sync Module documentation**

- `POLES_MODULE_SPECIFICATION.md` - Requirements and spec
- `POLES_MODULE_FINAL_SPEC.md` - Final implementation spec
- `POLES_MODULE_IMPLEMENTATION.md` - Implementation details
- `POLES_SYNC_QUICK_START.md` - Quick start guide
- `POLES_VS_OES_SYNC_GUIDE.md` - Comparison guide
- `POLES_DATA_ANALYSIS.md` - Data analysis results
- `POLES_MODULE_PLAN.md` - Development plan

### `/docs/sessions/`
**Session summaries and work logs**

- `AGENT_PLAN.md` - Agent development planning
- `AGENT_TEST_PLAN.md` - Agent testing documentation
- `FIREWALL_LOCKOUT_FIX.md` - Firewall recovery session
- `ORGANIZATION_SUMMARY.md` - File organization session
- `PAGES_SEPARATION_VERIFIED.md` - UI separation verification
- `POLES_SYNC_DEPLOYED.md` - Poles deployment session
- `PROFESSIONAL_THEME_APPLIED.md` - Theme update session
- `SPECIALIZED_AGENT_RECOMMENDATION.md` - Agent recommendations
- `SUMMARY.md` - General session summary
- `TEST_RESULTS.md` - Test execution results
- `WHY_AGENTS_ARE_BENEFICIAL.md` - Agent benefits documentation

### `/docs/archive/`
**Deprecated or historical documentation**

- `CLAUDE_INSTRUCTIONS.md` - Old Claude instructions (superseded by /CLAUDE.md)
- `claude.md` - Original instructions
- `CSV_AUTOMATION_GUIDE.md` - Old CSV automation docs
- `jaun-import-process.md` - Old import process notes
- `JAUN_OES_IMPORT_AUTOMATION_GUIDE.md` - Old Jaun import guide
- `STORAGE_REPORT.md` - Historical storage analysis
- `UPLOAD_INVESTIGATION_RESULTS.md` - Upload investigation notes

### Root `/docs/` Files

- **ERROR_LOG.md** - 📋 **CHECK FIRST for troubleshooting!** Historical errors with fixes
- **TROUBLESHOOTING.md** - Common issues and solutions
- **SYNC_MODULE_REPLICATION_GUIDE.md** - 🛠️ **Complete guide to create new sync modules** (for Claude agents)
- **ACCESS.md** - Access control and authentication
- **BACKUP_SYSTEM.md** - Automated backup configuration
- **CUSTOM_DOMAIN.md** - Custom domain setup guide
- **DEPLOYMENT.md** - General deployment information
- **DEPLOYMENT_STATUS.md** - Current deployment status
- **HEIN_ACCESS_GUIDE.md** - User access guide for Hein
- **QUICKSTART_CUSTOM_DOMAIN.md** - Quick custom domain setup

---

## 🎯 Common Tasks

### Troubleshooting Workflow
1. ✅ **Check [ERROR_LOG.md](ERROR_LOG.md) first** - Most issues already documented with solutions
2. Review [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for common patterns
3. Check relevant module docs (OES/Poles)
4. Review database schema if data-related
5. Check deployment guides for infrastructure issues

### Database Operations
1. Connection info: `docs/database/QUICK_REFERENCE.md`
2. Common queries: `docs/database/USEFUL_DB_QUERIES.sql`
3. Schema reference: `docs/database/QFIELDCLOUD_DATABASE_SCHEMA.md`

### Deployment Tasks
1. Quick deploy: `docs/deployment/DEPLOY_NOW.md`
2. Recovery: `docs/deployment/EMERGENCY_RECOVERY.md`
3. Full guide: `docs/deployment/DEPLOYMENT_SUMMARY.md`

### Sync Module Work
- **OES Sync**: Start with `docs/oes-sync/QUICK_START_OES_SYNC.md`
- **Poles Sync**: Start with `docs/poles-sync/POLES_SYNC_QUICK_START.md`

---

## 📝 File Naming Conventions

- `README.md` - Index/overview for a directory
- `QUICK_START_*.md` - Quick start guides
- `*_GUIDE.md` - Step-by-step guides
- `*_SUMMARY.md` - Summary/overview documents
- `*_SPECIFICATION.md` - Technical specifications
- `*_IMPLEMENTATION.md` - Implementation details
- `*_ANALYSIS.md` - Analysis results

---

## 🔗 External Resources

- **QField Docs**: https://docs.qfield.org
- **QFieldCloud Docs**: https://docs.qfield.org/cloud/
- **PostGIS Docs**: https://postgis.net/documentation/
- **Production URL**: https://qfield.fibreflow.app
- **OES Sync UI**: http://72.61.166.168:3000
- **Poles Sync UI**: http://72.61.166.168:3001

---

*Last updated: 2025-11-26*
*Documentation structure: Organized by category for easy navigation*
