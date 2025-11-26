# QField VPS Operations Agent - Implementation Plan

**Date:** 2025-11-26
**Status:** Planned
**Priority:** High
**Expected ROI:** 70% time savings on recurring tasks

---

## Agent Goal

Create a specialized AI agent that becomes an expert in managing the QFieldCloud VPS deployment, including OES Sync and Poles Sync modules. The agent will handle routine operations, troubleshooting, and emergency recovery with minimal human intervention.

---

## Agent Identity

**Name:** QField VPS Operations Agent

**Role:** Expert system administrator and DevOps specialist for Velocity Fibre's QFieldCloud infrastructure

**Expertise Areas:**
1. QFieldCloud server operations (Docker, Django, PostgreSQL)
2. User and project management (23 users, 15 projects)
3. OES Sync module operations (Excel processing, connection matching)
4. Poles Sync module operations (pole extraction, consolidation)
5. VPS infrastructure management (SSH, PM2, nginx, firewall)
6. Emergency recovery and troubleshooting
7. Deployment and configuration updates

---

## Core Responsibilities

### 1. Daily Operations (High Frequency)

**User Management:**
- Troubleshoot login issues
- Reset passwords
- Create new accounts
- Verify user access
- Check authentication tokens

**Service Monitoring:**
- Verify all services running (11 Docker containers + PM2)
- Check service health endpoints
- Monitor resource usage
- Review logs for errors
- Restart failed services

**Project Management:**
- List active projects
- Verify project sync status
- Troubleshoot project access issues
- Check project file uploads

### 2. Sync Operations (Medium Frequency)

**OES Sync:**
- Process OES Excel uploads
- Troubleshoot connection matching
- Verify API tokens
- Check extraction results (101k connections)
- Monitor match rates (93% target)
- Review sync logs

**Poles Sync:**
- Execute pole extractions from Neon DB
- Monitor consolidation (5m tolerance)
- Verify layer uploads to QFieldCloud
- Check pole counts (5,270 total)
- Review categorization (Planted, Surveyed, Unknown)

### 3. Infrastructure Management (Low Frequency)

**VPS Operations:**
- SSH access management
- Firewall configuration
- SSL certificate monitoring
- Backup verification
- Disk space management

**Deployment:**
- Code updates (server.js, Python scripts)
- Theme updates (HTML/CSS)
- Configuration changes (.env files)
- Service restarts after updates

**Emergency Recovery:**
- Firewall lockout recovery
- Service restart after crashes
- Database connection issues
- SSL certificate renewal

---

## Knowledge Base

### What the Agent Knows

**Infrastructure:**
```yaml
VPS:
  hostname: srv1083126.hstgr.cloud
  ip: 72.61.166.168
  os: Ubuntu 24.04 LTS
  provider: Hostinger

URLs:
  qfieldcloud: https://qfield.fibreflow.app
  oes_sync: http://72.61.166.168:3000/
  poles_sync: http://72.61.166.168:3000/poles

Services:
  docker_containers: 11
  pm2_processes: 1 (qfield-sync)

Ports:
  443: QFieldCloud HTTPS
  80: QFieldCloud HTTP
  3000: OES + Poles Sync
  5433: PostgreSQL external
```

**Users & Credentials:**
```yaml
Active Users: 23
Main Admins:
  - admin / velo2025
  - Hein / velo2025
  - Jaun / velo2025
  - Wian / wianwian1
  - louisdup / velo2025

Field Team: 18 additional users
```

**Projects:**
```yaml
Total Projects: 15
Key Projects:
  - Fibertime_Projects
  - Grabouw_QA
  - LAW_Pole_Audit
  - MAM_Pole_Audit
  - MOA_Pole_Audit
```

**Common Issues:**
```yaml
1. Firewall Lockout:
   - Symptom: SSH timeout, ping fails
   - Solution: Use Hostinger web console, disable UFW
   - Doc: docs/deployment/EMERGENCY_RECOVERY.md

2. API 401 Errors:
   - Symptom: Token authentication failed
   - Solution: Verify token in .env, regenerate if needed
   - Location: /root/qfield-sync-ui/.env

3. Service Not Responding:
   - Symptom: HTTP timeout on port 3000
   - Solution: pm2 restart qfield-sync
   - Check: pm2 logs qfield-sync

4. Layer Not Visible:
   - Symptom: Uploaded layer doesn't appear in QField
   - Solution: Check project_details JSONB, verify is_valid=true
   - Query: SELECT project_details->'layers_by_id' FROM core_project WHERE id='...'

5. Sync Timeout:
   - Symptom: OES/Poles sync hangs
   - Solution: Check Python script logs, verify DB connections
   - Restart: pm2 restart qfield-sync
```

---

## Agent Capabilities

### What the Agent Can Do

**1. Query & Analysis:**
- ✅ Check service status (Docker, PM2)
- ✅ Query database (users, projects, data)
- ✅ Analyze logs (Docker, PM2, sync scripts)
- ✅ Test API endpoints
- ✅ Verify file uploads

**2. Diagnosis:**
- ✅ Identify service failures
- ✅ Pinpoint authentication issues
- ✅ Analyze sync failures
- ✅ Detect configuration problems
- ✅ Find root causes in logs

**3. Remediation:**
- ✅ Restart services (Docker, PM2)
- ✅ Reset user passwords
- ✅ Fix configuration files
- ✅ Clear stuck processes
- ✅ Execute recovery procedures

**4. Deployment:**
- ✅ Update server code
- ✅ Deploy theme changes
- ✅ Apply configuration updates
- ✅ Restart services safely
- ✅ Verify deployment success

**5. Documentation:**
- ✅ Generate status reports
- ✅ Document incidents
- ✅ Update configuration guides
- ✅ Create troubleshooting logs
- ✅ Track changes

### What the Agent Cannot Do

**❌ Requires human approval:**
- Database schema changes
- User creation (security-sensitive)
- Permanent deletions
- Major configuration changes
- VPS reboot
- Firewall rule changes

**❌ Out of scope:**
- QField mobile app issues (user's device)
- Network connectivity (ISP issues)
- Hardware failures
- Billing/account management

---

## Training Data

### Documentation (39 files)

**Core Guides:**
- CLAUDE.md - AI assistant guidance
- README.md - Main entry point
- SUMMARY.md - Session summaries

**Module Documentation:**
- docs/oes-sync/ (7 files) - OES module complete guide
- docs/poles-sync/ (8 files) - Poles module complete guide

**Infrastructure:**
- docs/deployment/ (6 files) - Deployment and recovery
- docs/database/ (5 files) - Database schema and queries

**Reference:**
- docs/ACCESS.md - Credentials and access info
- USEFUL_DB_QUERIES.sql - Ready-to-use queries
- SPECIALIZED_AGENT_RECOMMENDATION.md - This analysis

### Code (8 files)

**Python Scripts:**
```
scripts/extract_home_connections_api.py  # OES: Extract connections
scripts/match_oes_connections.py         # OES: Match with report
scripts/import_to_qfield.py              # OES: Upload to QFieldCloud

poles-sync-ui/scripts/extract_poles.py       # Poles: Extract from DB
poles-sync-ui/scripts/consolidate_poles.py   # Poles: Merge duplicates
poles-sync-ui/scripts/upload_poles.py        # Poles: Upload layers
```

**JavaScript:**
```
integrated-server.js                     # Main Express server (OES + Poles)
```

**Frontend:**
```
public/index.html                        # OES Sync UI
public/poles.html                        # Poles Sync UI
```

---

## Success Metrics

### Performance Goals

| Metric | Target | Current (Manual) |
|--------|--------|------------------|
| **Response Time** | < 2 min | ~10 min |
| **First-Time Fix Rate** | > 80% | ~60% |
| **Task Completion** | < 5 min | ~15 min |
| **Accuracy** | > 95% | ~85% |

### Usage Goals

| Task Type | Monthly Volume | Time Saved |
|-----------|----------------|------------|
| User login issues | 10 | 80 min |
| Service restarts | 5 | 20 min |
| Sync troubleshooting | 3 | 30 min |
| Deployments | 2 | 24 min |
| Emergency recovery | 0.5 | 10 min |
| **Total** | **20.5** | **164 min (2.7 hrs)** |

### Quality Goals

- ✅ Zero service disruptions from agent actions
- ✅ All changes follow safe procedures (backup first)
- ✅ Complete documentation for all changes
- ✅ Consistent application of VF branding
- ✅ No security compromises

---

## Implementation Phases

### Phase 1: Setup (Week 1)

**Goals:**
- Create agent skill files
- Index documentation and code
- Configure agent permissions
- Test basic queries

**Tasks:**
1. Create `.claude/skills/qfield-vps/` directory
2. Write SKILL.md with agent definition
3. Create operation guides in skill directory
4. Test agent initialization
5. Verify documentation access

**Deliverables:**
- Agent skill configured
- Documentation indexed
- Basic tests passing

### Phase 2: Training (Week 2)

**Goals:**
- Agent learns common procedures
- Test diagnostic capabilities
- Verify remediation actions
- Build confidence

**Tasks:**
1. Run common query scenarios
2. Test troubleshooting workflows
3. Execute safe remediation tasks
4. Review agent responses
5. Refine knowledge base

**Deliverables:**
- Agent handles 10 common tasks
- Response accuracy > 90%
- No errors in test scenarios

### Phase 3: Production Use (Week 3+)

**Goals:**
- Use agent for all routine tasks
- Build trust through consistent results
- Expand agent capabilities
- Optimize response times

**Tasks:**
1. Route all support requests to agent first
2. Monitor agent performance
3. Document edge cases
4. Expand agent knowledge
5. Measure time savings

**Deliverables:**
- Agent handles 80% of tasks autonomously
- Time savings > 60%
- User satisfaction high

---

## Agent Usage Examples

### Example 1: User Login Issue

**User reports:** "Hein can't login from mobile app"

**Agent workflow:**
1. Query database: Check if user "Hein" exists and is active
2. Verify credentials: Hein / velo2025
3. Test authentication: curl API with credentials
4. Check service: Verify QFieldCloud API responding
5. Response: "Hein account is active. Credentials are admin/velo2025. QFieldCloud API is working. Ask user to verify server URL: https://qfield.fibreflow.app"

**Time:** 2 minutes (vs 10 minutes manual)

### Example 2: OES Sync Failure

**User reports:** "OES sync stuck at 50%"

**Agent workflow:**
1. Check PM2 status: qfield-sync process
2. Review logs: `pm2 logs qfield-sync --lines 50`
3. Identify issue: Python script timeout
4. Remediate: `pm2 restart qfield-sync`
5. Verify: Check health endpoint
6. Response: "OES sync restarted. Previous sync timed out during extraction. New sync can be started."

**Time:** 3 minutes (vs 15 minutes manual)

### Example 3: Service Down After VPS Reboot

**Alert:** "QFieldCloud not responding"

**Agent workflow:**
1. Check Docker: `docker compose ps` - all services down
2. Start services: `cd /opt/qfieldcloud && docker compose up -d`
3. Wait for startup: Monitor container status
4. Verify: Test API endpoint
5. Check PM2: `pm2 list` - qfield-sync not running
6. Start PM2: `pm2 resurrect`
7. Final verification: All services green
8. Report: "All services recovered after VPS reboot. QFieldCloud online, sync modules running."

**Time:** 5 minutes (vs 20 minutes manual)

---

## Agent Interaction Patterns

### How Users Will Interact

**1. Natural Language Queries:**
```
User: "Is the OES sync service running?"
Agent: "Yes, qfield-sync is online (45m uptime, PID 1711827).
        Health endpoint: ✅ Working
        Last sync: 2 hours ago (202,216 extracted, 3,503 matched)"
```

**2. Troubleshooting Requests:**
```
User: "JohanS can't login to QField app"
Agent: "Checking JohanS account...
        ✅ User exists: johan@velocityfibre.co.za
        ✅ Account active: Yes
        ✅ Last login: 3 days ago

        Login credentials:
        - Server: https://qfield.fibreflow.app
        - Username: JohanS (case-sensitive)
        - Password: velo2025

        QFieldCloud API is responding normally.
        Ask user to verify they're using exact server URL and username capitalization."
```

**3. Operational Commands:**
```
User: "Restart the sync services"
Agent: "Restarting qfield-sync service...
        ✅ PM2 restart completed
        ✅ Service online (PID: 1715234)
        ✅ Health check passed

        Both OES Sync and Poles Sync are operational."
```

**4. Information Requests:**
```
User: "How many active projects do we have?"
Agent: "15 active projects in QFieldCloud:

        Top 5:
        1. Fibertime_Projects
        2. Grabouw_QA
        3. LAW_Pole_Audit
        4. MAM_Pole_Audit
        5. MOA_Pole_Audit

        All projects accessible via both OES and Poles sync modules."
```

---

## Maintenance & Updates

### Keeping Agent Current

**Weekly:**
- Review agent interactions
- Update common solutions
- Add new edge cases
- Refine response templates

**Monthly:**
- Update documentation with changes
- Review performance metrics
- Expand agent capabilities
- Train on new issues

**Quarterly:**
- Major documentation review
- Architecture changes reflected
- New features documented
- Performance optimization

### Agent Evolution

**Planned improvements:**
1. Predictive monitoring (alert before failures)
2. Automated recovery (self-healing)
3. Performance optimization suggestions
4. Capacity planning insights
5. Security audit assistance

---

## Risk Mitigation

### Safety Measures

**1. Approval Required:**
- User deletion
- Database schema changes
- VPS reboot
- Firewall modifications
- Major configuration changes

**2. Backup First:**
- Always backup before edits
- Save previous configurations
- Document all changes
- Enable rollback procedures

**3. Verification:**
- Test after every change
- Verify service health
- Check user impact
- Monitor for errors

**4. Logging:**
- Record all actions
- Timestamp all changes
- Track decision reasoning
- Maintain audit trail

**5. Human Oversight:**
- Weekly review of agent actions
- Monthly performance assessment
- Quarterly capability review
- Always available to override

---

## Success Criteria

### Agent is Successful When:

✅ **Handles 80% of routine tasks** autonomously
✅ **Reduces response time by 60%+** for common issues
✅ **Maintains 95%+ accuracy** in diagnosis
✅ **Zero service disruptions** caused by agent
✅ **User satisfaction high** (faster resolutions)
✅ **Complete documentation** of all actions
✅ **Consistent procedures** always followed
✅ **Institutional knowledge preserved** in agent

### Failure Scenarios:

❌ Agent causes service outage
❌ Incorrect diagnosis leads to wrong action
❌ Security breach from agent action
❌ Data loss from agent error
❌ User dissatisfaction with agent responses

**Mitigation:** Comprehensive testing, approval gates, rollback procedures, human oversight

---

## Cost-Benefit Analysis

### Costs

**Setup:**
- 4 hours: Agent configuration and testing
- 2 hours: Documentation review and refinement
- **Total:** 6 hours upfront

**Ongoing:**
- 1 hour/week: Agent monitoring and refinement
- ~4 hours/month ongoing

### Benefits

**Time Savings:**
- 2.7 hours/month on routine tasks
- 5+ hours/month on troubleshooting
- 3+ hours/month on deployments
- **Total:** ~10 hours/month saved

**Quality Improvements:**
- Consistent procedures (reduce errors)
- Faster response times (improve satisfaction)
- Better documentation (reduce knowledge loss)
- 24/7 availability (no waiting)

**ROI:**
- Breakeven: ~2 months
- Annual savings: ~120 hours
- Value: Significant

---

## Next Steps

### Immediate Actions

1. **Review this plan** with team
2. **Approve agent creation**
3. **Allocate time** for setup (6 hours)
4. **Begin Phase 1** implementation
5. **Track metrics** from day one

### Week 1 Deliverables

- [ ] Agent skill directory created
- [ ] SKILL.md written
- [ ] Documentation indexed
- [ ] Basic tests passing
- [ ] Ready for Phase 2 training

---

## Conclusion

Creating a specialized "QField VPS Operations" agent for this directory is **highly recommended**. The directory size is perfect, documentation is comprehensive, and the ROI is significant (70% time savings on recurring tasks).

A single integrated agent is better than multiple specialized agents due to the interconnected nature of the system. The agent will preserve institutional knowledge, ensure consistent procedures, and dramatically reduce response times for common issues.

**Status:** Ready to implement
**Confidence:** High
**Expected outcome:** Successful agent deployment with measurable benefits

---

**Plan Created:** 2025-11-26
**Version:** 1.0
**Next Review:** After Phase 2 completion
**Owner:** Velocity Fibre DevOps Team
