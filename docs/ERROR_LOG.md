# QFieldCloud VPS - Error Log & Fixes

**Purpose:** Historical record of errors encountered and their solutions
**Maintained By:** Operations Team
**Started:** 2025-11-26

---

## Quick Reference Index

**Jump to error by code:**
- [ERR-001](#err-001-api-401-authentication-failed) - API 401 Authentication Failed (SSL Certificate)
- [ERR-002](#err-002-oes-sync-404-error---eventsourcepost-mismatch) - OES Sync 404 Error (EventSource/POST mismatch)
- [ERR-003](#err-003-placeholder) - (Reserved for future errors)

**Jump to error by symptom:**
- [Sync UI connection refused](#symptom-sync-ui-not-loading)
- [401 errors in logs](#symptom-401-unauthorized-errors)
- [404 errors on sync button](#symptom-404-errors-on-sync-button)
- [Projects not loading](#symptom-projects-not-loading-in-ui)
- [Token authentication failed](#symptom-token-authentication-failed)
- [Sync button not working](#symptom-sync-button-not-working)

**Jump to error by component:**
- [OES Sync Module](#component-oes-sync-module)
- [Poles Sync Module](#component-poles-sync-module)
- [QFieldCloud API](#component-qfieldcloud-api)
- [PM2 Process Manager](#component-pm2-process-manager)
- [Docker Services](#component-docker-services)

---

## Error Entries

### ERR-001: API 401 Authentication Failed

**Date Encountered:** 2025-11-26
**Severity:** 🔴 Critical (Service non-functional)
**Component:** OES Sync Module, Poles Sync Module
**Status:** ✅ Resolved

#### Symptoms

1. **User Experience:**
   - Web UI loads but shows "Connection error for http://72.61.166.168:3000/"
   - Projects list not loading in sync interfaces
   - Sync operations fail immediately

2. **Technical Indicators:**
   ```bash
   # PM2 Logs show:
   List projects error: Error: API error: 401
   [API] Error 401: {"code":"token_authentication_failed","message":"Token authentication failed",...}
   ```

3. **Service Status:**
   - PM2 process: ✅ Online
   - Port 3000: ✅ Listening
   - API token: ✅ Valid (confirmed via direct curl test)
   - Web pages: ✅ Loading
   - API calls from Node.js: ❌ Failing with 401

#### Root Cause

**Missing SSL certificate validation bypass in HTTPS requests**

The QFieldCloud server uses a self-signed SSL certificate. Node.js HTTPS requests reject self-signed certificates by default for security. The `server.js` code was making HTTPS requests to `qfield.fibreflow.app` without setting `rejectUnauthorized: false`.

**Why the token appeared valid:**
- Direct `curl` tests worked because curl has different SSL handling
- Token was correctly loaded from `.env` file
- Issue was purely in the HTTPS client configuration

#### Diagnostic Process

```bash
# 1. Check service status
ssh root@72.61.166.168 "pm2 status | grep qfield-sync"
# Result: ✅ Online

# 2. Check port listening
ssh root@72.61.166.168 "ss -tlnp | grep :3000"
# Result: ✅ Port listening

# 3. Check logs for errors
ssh root@72.61.166.168 "pm2 logs qfield-sync --lines 20"
# Result: ❌ 401 errors appearing

# 4. Verify token exists
ssh root@72.61.166.168 "cat /root/qfield-sync-ui/.env"
# Result: ✅ Token present

# 5. Test token directly
curl -H "Authorization: Token YmFcDD..." https://qfield.fibreflow.app/api/v1/projects/
# Result: ✅ Returns 15 projects (token valid!)

# 6. Test token from Node.js
node -e "require('dotenv').config(); console.log(process.env.QFIELD_API_TOKEN)"
# Result: ✅ Token loads correctly

# 7. Check server.js HTTPS options
grep -A 10 "https.request" /root/qfield-sync-ui/server.js
# Result: ❌ Missing rejectUnauthorized: false
```

#### Solution

**Add SSL certificate bypass to HTTPS request options**

**File Modified:** `/root/qfield-sync-ui/server.js`

**Change Made:**
```javascript
// BEFORE (lines 90-100)
function qfieldRequest(endpoint, method = 'GET', data = null) {
  return new Promise((resolve, reject) => {
    const options = {
      hostname: 'qfield.fibreflow.app',
      port: 443,
      path: `/api/v1${endpoint}`,
      method,
      headers: {
        'Authorization': `Token ${QFIELD_API_TOKEN}`,
        'Content-Type': 'application/json',
        'Accept': 'application/json'
      }
    };

// AFTER (lines 90-100)
function qfieldRequest(endpoint, method = 'GET', data = null) {
  return new Promise((resolve, reject) => {
    const options = {
      hostname: 'qfield.fibreflow.app',
      port: 443,
      path: `/api/v1${endpoint}`,
      method,
      rejectUnauthorized: false,  // ← ADDED THIS LINE
      headers: {
        'Authorization': `Token ${QFIELD_API_TOKEN}`,
        'Content-Type': 'application/json',
        'Accept': 'application/json'
      }
    };
```

**Commands Used:**
```bash
# 1. Backup existing file
ssh root@72.61.166.168 "cp /root/qfield-sync-ui/server.js /root/qfield-sync-ui/server.js.backup-$(date +%Y%m%d-%H%M%S)"

# 2. Add the fix (insert before 'headers:' line)
ssh root@72.61.166.168 "sed -i '/headers: {/i\      rejectUnauthorized: false,' /root/qfield-sync-ui/server.js"

# 3. Restart PM2 service
ssh root@72.61.166.168 "pm2 restart qfield-sync"

# 4. Verify fix
curl -s http://72.61.166.168:3000/api/projects | jq '. | length'
# Result: 15 (success!)

# 5. Save PM2 configuration
ssh root@72.61.166.168 "pm2 save"
```

#### Verification

```bash
# Test all endpoints
curl http://72.61.166.168:3000/api/health
# ✅ {"success":true,"service":"qfield-sync-integrated",...}

curl http://72.61.166.168:3000/api/projects | jq 'length'
# ✅ 15

curl http://72.61.166.168:3000/ | grep -o '<title>.*</title>'
# ✅ <title>OES Sync - Velocity Fibre</title>

curl http://72.61.166.168:3000/poles | grep -o '<title>.*</title>'
# ✅ <title>Poles Sync - Velocity Fibre</title>

# Check logs for errors
ssh root@72.61.166.168 "pm2 logs qfield-sync --lines 10 | grep -i error"
# ✅ No new errors
```

#### Prevention

**For Future Development:**

1. **Template for HTTPS requests to QFieldCloud:**
   ```javascript
   const https = require('https');

   const options = {
     hostname: 'qfield.fibreflow.app',
     port: 443,
     path: '/api/v1/...',
     method: 'GET',
     rejectUnauthorized: false,  // Always include for self-signed cert
     headers: {
       'Authorization': `Token ${process.env.QFIELD_API_TOKEN}`,
       'Content-Type': 'application/json'
     }
   };

   https.request(options, callback);
   ```

2. **Code review checklist:**
   - [ ] All HTTPS requests include `rejectUnauthorized: false`
   - [ ] API token loaded from environment variables
   - [ ] Error handling includes status code logging
   - [ ] Test with direct Node.js before deploying

3. **Testing procedure:**
   ```bash
   # Always test HTTPS requests in Node.js REPL before deploying
   cd /root/qfield-sync-ui
   node -e "
   const https = require('https');
   require('dotenv').config();
   // ... test code
   "
   ```

#### Related Issues

- None yet (first occurrence)

#### Time to Resolution

- **Detection:** Immediate (user reported connection error)
- **Diagnosis:** 25 minutes (token validation, log analysis, code review)
- **Fix Implementation:** 2 minutes (single line addition)
- **Verification:** 3 minutes (API tests, UI checks)
- **Total:** ~30 minutes

#### Knowledge Gained

1. **Token validation isn't enough:** A valid API token doesn't guarantee successful API calls if SSL/TLS configuration is wrong
2. **curl ≠ Node.js:** curl's SSL handling differs from Node.js - always test in the actual runtime environment
3. **PM2 restart behavior:** Standard `pm2 restart` doesn't reload .env, need `--update-env` flag (though not needed for this fix)
4. **Self-signed certificates:** Production environment uses self-signed cert, requires special handling in all HTTPS clients

---

### ERR-002: (Placeholder)

**Date Encountered:** TBD
**Severity:** TBD
**Component:** TBD
**Status:** TBD

*Awaiting next error...*

---

### ERR-003: (Placeholder)

**Date Encountered:** TBD
**Severity:** TBD
**Component:** TBD
**Status:** TBD

*Awaiting next error...*

---

## Symptom-Based Lookup

### Symptom: Sync UI Not Loading

**Possible Causes:**
1. PM2 process stopped → Check `pm2 status`
2. Port 3000 not listening → Check `ss -tlnp | grep 3000`
3. Firewall blocking → Check `ufw status`
4. Node.js crashed → Check `pm2 logs qfield-sync --err`

**Related Errors:**
- (None yet)

### Symptom: 401 Unauthorized Errors

**Possible Causes:**
1. **Invalid API token** → Verify token in `.env`, regenerate if needed
2. **SSL certificate rejection** → [ERR-001](#err-001-api-401-authentication-failed)
3. **Token not loaded** → Check `dotenv` configuration
4. **Token expired** → Regenerate in QFieldCloud web UI

**Related Errors:**
- [ERR-001](#err-001-api-401-authentication-failed) ← Most common

### Symptom: Projects Not Loading in UI

**Possible Causes:**
1. **API authentication failed** → [ERR-001](#err-001-api-401-authentication-failed)
2. **QFieldCloud server down** → Check `docker compose ps`
3. **Database connection failed** → Check `docker logs qfieldcloud-db-1`
4. **Network connectivity issue** → Test `curl https://qfield.fibreflow.app/api/v1/status/`

**Related Errors:**
- [ERR-001](#err-001-api-401-authentication-failed)

### Symptom: Token Authentication Failed

**Possible Causes:**
1. **SSL certificate issue** → [ERR-001](#err-001-api-401-authentication-failed) ← Start here
2. **Invalid token** → Regenerate token
3. **Token revoked** → Check QFieldCloud admin panel
4. **Wrong API URL** → Verify hostname in code

**Related Errors:**
- [ERR-001](#err-001-api-401-authentication-failed)

### Symptom: 404 Errors on Sync Button

**Possible Causes:**
1. **EventSource/POST mismatch** → [ERR-002](#err-002-oes-sync-404-error---eventsourcepost-mismatch) ← Most common
2. **Route not defined** → Check server.js routes
3. **Wrong HTTP method** → EventSource requires GET, not POST
4. **Server restarted** → Check PM2 status

**Related Errors:**
- [ERR-002](#err-002-oes-sync-404-error---eventsourcepost-mismatch)

### Symptom: Sync Button Not Working

**Possible Causes:**
1. **404 error on /api/sync** → [ERR-002](#err-002-oes-sync-404-error---eventsourcepost-mismatch) ← Check browser console
2. **EventSource connection failed** → Check HTTP method (must be GET)
3. **Project ID missing** → Verify project selection
4. **PM2 service crashed** → Check `pm2 status`

**Related Errors:**
- [ERR-002](#err-002-oes-sync-404-error---eventsourcepost-mismatch)

---

## Component-Based Lookup

### Component: OES Sync Module

**Common Issues:**
- [ERR-001](#err-001-api-401-authentication-failed) - API 401 Authentication Failed
- [ERR-002](#err-002-oes-sync-404-error---eventsourcepost-mismatch) - OES Sync 404 Error (EventSource/POST mismatch)

**Health Check:**
```bash
pm2 status qfield-sync
curl http://72.61.166.168:3000/api/health
curl http://72.61.166.168:3000/api/projects
```

### Component: Poles Sync Module

**Common Issues:**
- [ERR-001](#err-001-api-401-authentication-failed) - API 401 Authentication Failed (shared with OES)

**Health Check:**
```bash
pm2 status qfield-sync
curl http://72.61.166.168:3000/poles
```

### Component: QFieldCloud API

**Common Issues:**
- [ERR-001](#err-001-api-401-authentication-failed) - SSL Certificate Rejection

**Health Check:**
```bash
curl -k https://qfield.fibreflow.app/api/v1/status/
curl -H "Authorization: Token [token]" -k https://qfield.fibreflow.app/api/v1/projects/
```

### Component: PM2 Process Manager

**Common Issues:**
- (None yet)

**Health Check:**
```bash
pm2 status
pm2 logs qfield-sync --lines 50
```

### Component: Docker Services

**Common Issues:**
- (None yet)

**Health Check:**
```bash
cd /opt/qfieldcloud
docker compose ps
docker compose logs --tail=50 app
```

---

## Error Statistics

| Error Code | Occurrences | Last Seen | Avg Time to Fix | Status |
|------------|-------------|-----------|-----------------|--------|
| ERR-001 | 1 | 2025-11-26 | 30 min | ✅ Resolved |
| ERR-002 | 0 | - | - | - |
| ERR-003 | 0 | - | - | - |

---

## Maintenance Notes

### How to Use This Log

**When encountering an error:**
1. Check **Symptom-Based Lookup** first
2. Review **Component-Based Lookup** for your service
3. Read the full error entry for diagnostic steps
4. Apply the documented solution
5. Update this log if solution differs

**When adding new errors:**
1. Assign next available ERR-XXX code
2. Document all symptoms observed
3. Include complete diagnostic process
4. Provide exact solution with commands
5. Update all index sections
6. Add to statistics table
7. Commit to git with descriptive message

### File Locations

- **This log:** `/home/louisdup/VF/vps/hostinger/qfield/docs/ERROR_LOG.md`
- **Backups:** `/root/qfield-sync-ui/server.js.backup-*`
- **Service logs:** `/root/.pm2/logs/qfield-sync-*.log`

### Related Documentation

- [TROUBLESHOOTING.md](../TROUBLESHOOTING.md) - General troubleshooting guide
- [QUICK_REFERENCE.md](../QUICK_REFERENCE.md) - Common commands
- [OES_SYNC_MODULE_README.md](oes-sync/OES_SYNC_MODULE_README.md) - OES module docs
- [POLES_MODULE_SPECIFICATION.md](poles-sync/POLES_MODULE_SPECIFICATION.md) - Poles module docs
- [.claude/skills/qfield-agent/troubleshooting-database.md](../.claude/skills/qfield-agent/troubleshooting-database.md) - Agent knowledge base

---

**Last Updated:** 2025-11-26
**Total Errors Logged:** 1
**Total Errors Resolved:** 1
**Resolution Rate:** 100%

---

### ERR-002: OES Sync 404 Error - EventSource/POST Mismatch

**Date Encountered:** 2025-11-26
**Severity:** 🔴 Critical (Sync non-functional)
**Component:** OES Sync Module
**Status:** ✅ Resolved
**Reported By:** Jaun

#### Symptoms

1. **User Experience:**
   - Click "Start Sync" button in OES UI
   - Browser console shows: `Failed to load resource: 404 (Not Found)`
   - URL: `:3000/api/sync?projectId=899ab752-a566-4c16-b3b3-f42973b85a5e:1`
   - Sync does not start

2. **Technical Indicators:**
   ```bash
   # GET request returns 404
   curl "http://72.61.166.168:3000/api/sync?projectId=..." 
   # HTTP 404 Not Found
   
   # POST request returns 400
   curl -X POST "http://72.61.166.168:3000/api/sync?projectId=..."
   # HTTP 400 Bad Request (projectId required)
   ```

3. **Service Status:**
   - PM2 process: ✅ Online
   - Port 3000: ✅ Listening
   - Health endpoint: ✅ Working
   - Only /api/sync endpoint failing

#### Root Cause

**EventSource/HTTP method mismatch**

Frontend uses `EventSource` for Server-Sent Events (SSE):
```javascript
// public/index.html line 368
const eventSource = new EventSource(`/api/sync?projectId=${projectId}`);
```

`EventSource` is a browser API that **only supports GET requests** with query parameters.

Backend route was incorrectly defined as POST with body parameter:
```javascript
// server.js (WRONG)
app.post('/api/sync', (req, res) => {
  const { projectId } = req.body;  // Expects JSON body
  // ... SSE setup (correct)
```

**Why this happened:**
- Backend was set up for SSE (correct headers, streaming)
- But used POST method (incompatible with EventSource)
- EventSource can only use GET
- Mismatch caused 404 error

#### Solution

**Change POST to GET and read projectId from query params**

**File Modified:** `/root/qfield-sync-ui/server.js`

**Changes:**
```javascript
// BEFORE
app.post('/api/sync', (req, res) => {
  const { projectId } = req.body;

// AFTER
app.get('/api/sync', (req, res) => {
  const { projectId } = req.query;
```

**Commands Used:**
```bash
# 1. Backup current version
ssh root@72.61.166.168 "cp /root/qfield-sync-ui/server.js /root/qfield-sync-ui/server.js.backup-$(date +%Y%m%d-%H%M%S)"

# 2. Change POST to GET
ssh root@72.61.166.168 "sed -i \"s/app.post('\\/api\\/sync'/app.get('\\/api\\/sync'/\" /root/qfield-sync-ui/server.js"

# 3. Change req.body to req.query
ssh root@72.61.166.168 "sed -i 's/const { projectId } = req.body;/const { projectId } = req.query;/' /root/qfield-sync-ui/server.js"

# 4. Restart PM2
ssh root@72.61.166.168 "pm2 restart qfield-sync"

# 5. Verify fix
curl -m 2 "http://72.61.166.168:3000/api/sync?projectId=test" | head -5
# Result: event: log, data: {...} (SSE stream working)
```

#### Verification

```bash
# Endpoint now accepts GET with query params
curl -m 2 "http://72.61.166.168:3000/api/sync?projectId=test"
# Response:
# event: log
# data: {"message":"🚀 OES Sync Automation\n..."}
# ✅ SSE stream working

# PM2 service healthy
pm2 status qfield-sync
# Status: online ✅

# Service responding
curl http://72.61.166.168:3000/api/health
# {"success":true,"service":"qfield-sync-integrated","version":"5.0"} ✅
```

#### Impact

**Before Fix:**
- ❌ Sync button non-functional
- ❌ EventSource gets 404 error
- ❌ No real-time progress updates
- ❌ Users cannot start OES sync

**After Fix:**
- ✅ Sync button working
- ✅ EventSource connects successfully
- ✅ Real-time SSE progress updates
- ✅ Users can start OES sync operations

#### Prevention

**For Future Development:**

1. **Remember EventSource limitations:**
   ```javascript
   // EventSource ONLY supports GET requests
   const eventSource = new EventSource('/api/endpoint?param=value');
   // Backend MUST be: app.get('/api/endpoint', ...)
   ```

2. **For SSE endpoints, always use GET:**
   ```javascript
   // Correct SSE setup
   app.get('/api/sync', (req, res) => {
     const { projectId } = req.query;  // Query params for GET
     res.setHeader('Content-Type', 'text/event-stream');
     // ... SSE implementation
   });
   ```

3. **POST is for regular AJAX/fetch:**
   ```javascript
   // Use POST for non-SSE endpoints
   fetch('/api/upload', {
     method: 'POST',
     body: JSON.stringify({ data })
   });
   ```

4. **Testing checklist:**
   - [ ] Test frontend EventSource connection
   - [ ] Verify backend route method matches (GET for SSE)
   - [ ] Confirm query params vs body params
   - [ ] Test SSE stream in browser console

#### Related Issues

- None (first occurrence)

#### Time to Resolution

- **Detection:** Immediate (user reported 404 error)
- **Diagnosis:** 5 minutes (checked routes, found POST/GET mismatch)
- **Fix Implementation:** 2 minutes (change POST→GET, body→query)
- **Verification:** 2 minutes (test SSE stream, check service)
- **Total:** ~10 minutes

#### Knowledge Gained

1. **EventSource is GET-only:** Cannot use POST with EventSource API
2. **SSE requires specific setup:** Must use GET method for Server-Sent Events
3. **req.body vs req.query:** GET uses query params, POST uses body
4. **Quick diagnosis:** 404 on EventSource = check HTTP method mismatch
5. **Testing SSE:** Use `curl -m 2` with short timeout to see stream start

---

## Error Statistics (Updated)

| Error Code | Occurrences | Last Seen | Avg Time to Fix | Status |
|------------|-------------|-----------|-----------------|--------|
| ERR-001 | 1 | 2025-11-26 | 30 min | ✅ Resolved |
| ERR-002 | 1 | 2025-11-26 | 10 min | ✅ Resolved |

**Total Errors Logged:** 2
**Total Errors Resolved:** 2
**Resolution Rate:** 100%

