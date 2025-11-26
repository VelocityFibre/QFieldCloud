# Sync Module Replication Guide

**How to create a new sync module similar to OES Sync and Poles Sync**

This guide explains the architecture and provides a template for creating new web-based sync modules for QFieldCloud integration.

---

## 📋 Overview

Our sync modules follow a consistent **3-tier architecture**:

```
┌─────────────────────────────────────────────────────────┐
│  FRONTEND (HTML/CSS/JavaScript)                         │
│  - Single-page web UI                                   │
│  - Form inputs + action buttons                         │
│  - Real-time log output display                         │
└─────────────────┬───────────────────────────────────────┘
                  │ HTTP/JSON API + Server-Sent Events
┌─────────────────▼───────────────────────────────────────┐
│  BACKEND (Node.js/Express)                              │
│  - REST API endpoints                                   │
│  - Script execution + process management                │
│  - Database queries (optional)                          │
└─────────────────┬───────────────────────────────────────┘
                  │ spawn() child processes
┌─────────────────▼───────────────────────────────────────┐
│  SCRIPTS (Python/Bash)                                  │
│  - Data extraction                                      │
│  - Processing/transformation                            │
│  - QFieldCloud API integration                          │
└─────────────────────────────────────────────────────────┘
```

**Examples:**
- **OES Sync** (Port 3000): Upload Excel report → Match connections → Upload to QFieldCloud
- **Poles Sync** (Port 3001): Extract poles from DB → Consolidate → Upload to QFieldCloud

---

## 🏗️ Architecture Components

### 1. Backend Server (Node.js/Express)

**Purpose:** Handle HTTP requests, execute scripts, stream logs to frontend

**Key Technologies:**
- `express` - Web server framework
- `multer` - File upload handling (optional)
- `pg` - PostgreSQL client (if database queries needed)
- `child_process.spawn()` - Execute Python/Bash scripts
- Server-Sent Events (SSE) - Real-time log streaming

**File Structure:**
```
your-sync-module/
├── server.js              # Main Express server
├── package.json           # Dependencies
├── .env                   # Environment variables (not committed)
├── ecosystem.config.js    # PM2 process manager config
├── public/
│   └── index.html         # Frontend UI
├── scripts/
│   ├── extract.py         # Data extraction
│   ├── process.py         # Data processing
│   ├── upload.py          # Upload to QFieldCloud
│   └── wrapper.sh         # Orchestrates all scripts
└── data/                  # Output files
```

### 2. Frontend UI (Single HTML File)

**Purpose:** User interface for triggering syncs and monitoring progress

**Key Features:**
- Responsive card-based layout
- Form inputs (file upload, project selector, etc.)
- Action buttons (Start Sync, Clear Logs)
- Real-time log output (EventSource API)
- Status indicators and statistics

**Technologies:**
- Vanilla JavaScript (no framework required)
- CSS Grid/Flexbox for layout
- EventSource API for SSE
- Fetch API for HTTP requests

### 3. Processing Scripts (Python/Bash)

**Purpose:** Actual data processing logic

**Common Patterns:**
- Extract data from database or files
- Transform/filter/consolidate data
- Generate GeoJSON/GeoPackage files
- Upload to QFieldCloud via API
- Print progress messages to stdout (captured by Node.js)

---

## 🔌 API Endpoint Patterns

### Standard Endpoints

All sync modules should implement these:

#### 1. Health Check
```javascript
app.get('/health', (req, res) => {
    res.json({
        success: true,
        service: 'your-sync-module',
        version: '1.0.0',
        port: PORT,
        timestamp: new Date().toISOString()
    });
});
```

#### 2. Get Projects (Dropdown)
```javascript
// Option A: Query database directly
app.get('/api/projects', async (req, res) => {
    const result = await pool.query(`
        SELECT id, name, owner_id, created_at
        FROM core_project
        ORDER BY name
    `);

    res.json({
        success: true,
        projects: result.rows
    });
});

// Option B: Use QFieldCloud API
app.get('/api/projects', async (req, res) => {
    const projects = await qfieldRequest('/projects/');
    res.json({ success: true, projects });
});
```

#### 3. Sync Status
```javascript
let activeSyncProcess = null; // Global tracking variable

app.get('/api/sync-status', (req, res) => {
    res.json({
        success: true,
        isRunning: activeSyncProcess !== null,
        processId: activeSyncProcess ? activeSyncProcess.pid : null
    });
});
```

#### 4. Start Sync (with Real-Time Logs)
```javascript
app.post('/api/sync', (req, res) => {
    const { projectId, otherParam } = req.body;

    // Validation
    if (!projectId) {
        return res.status(400).json({
            success: false,
            error: 'Project ID is required'
        });
    }

    // Check if already running
    if (activeSyncProcess) {
        return res.status(409).json({
            success: false,
            error: 'Sync already in progress'
        });
    }

    console.log(`[SYNC] Starting for project: ${projectId}`);

    // Setup Server-Sent Events
    res.setHeader('Content-Type', 'text/event-stream');
    res.setHeader('Cache-Control', 'no-cache');
    res.setHeader('Connection', 'keep-alive');

    // Helper to send events
    const sendEvent = (type, data) => {
        if (!res.writableEnded) {
            res.write(`event: ${type}\ndata: ${JSON.stringify(data)}\n\n`);
        }
    };

    // Keep connection alive (every 15s)
    const keepAlive = setInterval(() => {
        if (!res.writableEnded) {
            res.write(':keepalive\n\n');
        }
    }, 15000);

    // Spawn script process
    const syncProcess = spawn('bash', [
        path.join(__dirname, 'scripts', 'sync-wrapper.sh'),
        projectId,
        otherParam
    ], {
        cwd: path.join(__dirname, 'scripts'),
        env: process.env
    });

    activeSyncProcess = syncProcess;

    let output = '';
    let hasError = false;

    // Capture stdout
    syncProcess.stdout.on('data', (data) => {
        const text = data.toString();
        output += text;
        console.log('[OUT]', text.trim());
        sendEvent('log', { message: text });
    });

    // Capture stderr
    syncProcess.stderr.on('data', (data) => {
        const text = data.toString();
        console.error('[ERR]', text.trim());
        sendEvent('error', { message: text });
        hasError = true;
    });

    // Process completion
    syncProcess.on('close', (code) => {
        clearInterval(keepAlive);
        activeSyncProcess = null;

        console.log(`[SYNC] Exited with code ${code}`);

        // Extract statistics from output (optional)
        const stats = extractStatsFromOutput(output);

        sendEvent('complete', {
            success: code === 0 && !hasError,
            code,
            stats,
            message: code === 0 ? 'Sync completed successfully' : 'Sync failed'
        });

        // Close connection after short delay
        setTimeout(() => {
            if (!res.writableEnded) {
                res.end();
            }
        }, 500);
    });

    // Handle client disconnect
    res.on('close', () => {
        clearInterval(keepAlive);
        console.log('[SYNC] Client disconnected');
    });
});
```

#### 5. Get Statistics (Optional)
```javascript
app.get('/api/stats', async (req, res) => {
    try {
        // Read from output file
        const statsFile = path.join(DATA_DIR, 'summary.json');

        if (!fs.existsSync(statsFile)) {
            return res.json({
                success: true,
                stats: null,
                message: 'No data available. Run sync first.'
            });
        }

        const stats = JSON.parse(fs.readFileSync(statsFile, 'utf-8'));

        res.json({
            success: true,
            stats
        });
    } catch (error) {
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});
```

---

## 🎨 Frontend Patterns

### HTML Structure

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Your Sync Module</title>
    <style>
        /* See existing modules for complete CSS */
        body { font-family: sans-serif; padding: 20px; }
        .container { max-width: 900px; margin: 0 auto; }
        .card { background: white; padding: 30px; border-radius: 12px; }
        /* ... */
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="card">
            <h1>Your Sync Module</h1>
            <p>Description of what this module does</p>
        </div>

        <!-- Status Display (optional) -->
        <div class="card">
            <div class="status-bar">
                <div class="status-item">
                    <div class="status-value" id="statValue1">-</div>
                    <div class="status-label">Metric 1</div>
                </div>
                <!-- More stats -->
            </div>
        </div>

        <!-- Input Form -->
        <div class="card">
            <h2>Configuration</h2>

            <div class="form-group">
                <label>Destination Project</label>
                <select id="projectSelect">
                    <option value="">Loading projects...</option>
                </select>
            </div>

            <!-- Additional inputs as needed -->

            <button id="syncButton" onclick="startSync()">
                Start Sync
            </button>
        </div>

        <!-- Log Output -->
        <div class="card">
            <h2>Sync Log</h2>
            <div id="logOutput" class="log-output"></div>
            <button onclick="clearLogs()">Clear Logs</button>
        </div>
    </div>

    <script>
        // See JavaScript patterns below
    </script>
</body>
</html>
```

### JavaScript Patterns

#### 1. Load Projects on Page Load
```javascript
async function loadProjects() {
    try {
        const response = await fetch('/api/projects');
        const data = await response.json();

        const select = document.getElementById('projectSelect');
        select.innerHTML = '<option value="">Select project...</option>';

        data.projects.forEach(project => {
            const option = document.createElement('option');
            option.value = project.id;
            option.textContent = project.name;
            select.appendChild(option);
        });
    } catch (error) {
        console.error('Error loading projects:', error);
        addLog('ERROR: Failed to load projects', 'error');
    }
}

// Run on page load
window.addEventListener('DOMContentLoaded', () => {
    loadProjects();
    loadStats(); // Optional
});
```

#### 2. Start Sync with Real-Time Logs
```javascript
let eventSource = null;

async function startSync() {
    const projectId = document.getElementById('projectSelect').value;

    if (!projectId) {
        alert('Please select a project');
        return;
    }

    const button = document.getElementById('syncButton');
    button.disabled = true;
    button.textContent = 'Syncing...';

    clearLogs();
    addLog('🚀 Starting sync...', 'info');

    try {
        const response = await fetch('/api/sync', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ projectId })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Sync failed');
        }

        // Listen to Server-Sent Events
        eventSource = new EventSource(`/api/sync?projectId=${projectId}`);

        eventSource.addEventListener('log', (e) => {
            const data = JSON.parse(e.data);
            addLog(data.message, 'log');
        });

        eventSource.addEventListener('error', (e) => {
            const data = JSON.parse(e.data);
            addLog(data.message, 'error');
        });

        eventSource.addEventListener('complete', (e) => {
            const data = JSON.parse(e.data);

            if (data.success) {
                addLog('✅ ' + data.message, 'success');

                // Display stats if available
                if (data.stats) {
                    addLog(`\nStatistics:`, 'info');
                    Object.entries(data.stats).forEach(([key, value]) => {
                        addLog(`  ${key}: ${value}`, 'info');
                    });
                }
            } else {
                addLog('❌ ' + data.message, 'error');
            }

            button.disabled = false;
            button.textContent = 'Start Sync';

            if (eventSource) {
                eventSource.close();
                eventSource = null;
            }
        });

        eventSource.onerror = () => {
            addLog('Connection lost', 'error');
            button.disabled = false;
            button.textContent = 'Start Sync';

            if (eventSource) {
                eventSource.close();
                eventSource = null;
            }
        };

    } catch (error) {
        addLog(`ERROR: ${error.message}`, 'error');
        button.disabled = false;
        button.textContent = 'Start Sync';
    }
}
```

#### 3. Log Output Helper
```javascript
function addLog(message, type = 'log') {
    const logOutput = document.getElementById('logOutput');
    const line = document.createElement('div');
    line.className = `log-line log-${type}`;
    line.textContent = `[${new Date().toLocaleTimeString()}] ${message}`;
    logOutput.appendChild(line);
    logOutput.scrollTop = logOutput.scrollHeight;
}

function clearLogs() {
    document.getElementById('logOutput').innerHTML = '';
}
```

---

## 🐍 Script Patterns

### Wrapper Script (Bash)
```bash
#!/bin/bash
# sync-wrapper.sh - Orchestrates all sync steps

set -e  # Exit on error

PROJECT_ID="$1"
SCRIPTS_DIR="$(dirname "$0")"
DATA_DIR="$SCRIPTS_DIR/../data"

echo "========================================"
echo "Starting Sync for Project: $PROJECT_ID"
echo "========================================"

# Step 1: Extract data
echo ""
echo "Step 1: Extracting data..."
python3 "$SCRIPTS_DIR/extract.py"

if [ $? -ne 0 ]; then
    echo "ERROR: Extraction failed"
    exit 1
fi

# Step 2: Process data
echo ""
echo "Step 2: Processing data..."
python3 "$SCRIPTS_DIR/process.py"

if [ $? -ne 0 ]; then
    echo "ERROR: Processing failed"
    exit 1
fi

# Step 3: Upload to QFieldCloud
echo ""
echo "Step 3: Uploading to QFieldCloud..."
python3 "$SCRIPTS_DIR/upload.py" "$PROJECT_ID"

if [ $? -ne 0 ]; then
    echo "ERROR: Upload failed"
    exit 1
fi

echo ""
echo "========================================"
echo "✅ Sync completed successfully!"
echo "========================================"
```

### Python Script Template
```python
#!/usr/bin/env python3
"""
Extract data from source (database, API, files, etc.)
"""

import sys
import json
import psycopg2
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / 'data'
DATA_DIR.mkdir(exist_ok=True)

def extract_data():
    """Extract data from source"""
    print("🔍 Connecting to database...")

    conn = psycopg2.connect(
        host='your-db-host',
        port=5432,
        database='your_db',
        user='user',
        password='pass'
    )

    cursor = conn.cursor()

    print("📥 Querying data...")
    cursor.execute("""
        SELECT id, name, geometry
        FROM your_table
        WHERE condition = true
    """)

    rows = cursor.fetchall()
    print(f"✅ Extracted {len(rows)} records")

    # Process and save
    output_file = DATA_DIR / 'extracted_data.json'
    with open(output_file, 'w') as f:
        json.dump(rows, f, indent=2)

    print(f"💾 Saved to: {output_file}")

    conn.close()
    return len(rows)

if __name__ == '__main__':
    try:
        count = extract_data()
        print(f"\n🎉 Extraction complete: {count} records")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ ERROR: {e}", file=sys.stderr)
        sys.exit(1)
```

---

## 📦 Deployment Setup

### 1. package.json
```json
{
  "name": "your-sync-module",
  "version": "1.0.0",
  "description": "Your sync module description",
  "main": "server.js",
  "scripts": {
    "start": "node server.js",
    "dev": "nodemon server.js"
  },
  "dependencies": {
    "express": "^4.18.2",
    "dotenv": "^16.0.3",
    "pg": "^8.11.0",
    "multer": "^1.4.5-lts.1"
  },
  "devDependencies": {
    "nodemon": "^3.0.1"
  }
}
```

### 2. .env (example - not committed)
```bash
PORT=3002
DB_HOST=your-db-host
DB_PORT=5432
DB_NAME=your_db
DB_USER=your_user
DB_PASSWORD=your_password
QFIELD_API_TOKEN=your_token
```

### 3. ecosystem.config.js (PM2)
```javascript
module.exports = {
  apps: [{
    name: 'your-sync-module',
    script: './server.js',
    instances: 1,
    autorestart: true,
    watch: false,
    max_memory_restart: '500M',
    env: {
      NODE_ENV: 'production',
      PORT: 3002
    },
    error_file: './logs/error.log',
    out_file: './logs/output.log',
    log_file: './logs/combined.log',
    time: true
  }]
};
```

### 4. Deploy to VPS
```bash
# 1. Copy files to VPS
rsync -avz -e "ssh -i ~/.ssh/qfield_vps" \
  --exclude node_modules --exclude data \
  /local/path/your-sync-module/ \
  root@72.61.166.168:/root/your-sync-module/

# 2. SSH to VPS
ssh -i ~/.ssh/qfield_vps root@72.61.166.168

# 3. Install dependencies
cd /root/your-sync-module
npm install

# 4. Start with PM2
pm2 start ecosystem.config.js
pm2 save

# 5. Verify
pm2 status
curl http://72.61.166.168:3002/health
```

---

## ✅ Checklist for New Module

### Backend
- [ ] Create `server.js` with Express setup
- [ ] Implement `/health` endpoint
- [ ] Implement `/api/projects` endpoint
- [ ] Implement `/api/sync` with SSE
- [ ] Implement `/api/sync-status` endpoint
- [ ] Add database connection (if needed)
- [ ] Add process tracking (`activeSyncProcess`)
- [ ] Add error handling and logging

### Frontend
- [ ] Create `public/index.html`
- [ ] Add header with title/description
- [ ] Add project selector dropdown
- [ ] Add sync button
- [ ] Add log output display
- [ ] Implement `loadProjects()` function
- [ ] Implement `startSync()` with EventSource
- [ ] Add CSS styling (responsive design)

### Scripts
- [ ] Create extraction script (Python/Bash)
- [ ] Create processing script
- [ ] Create upload script (QFieldCloud API)
- [ ] Create wrapper script (`sync-wrapper.sh`)
- [ ] Make scripts executable (`chmod +x`)
- [ ] Test scripts independently

### Deployment
- [ ] Create `package.json`
- [ ] Create `.env` file (add to `.gitignore`)
- [ ] Create `ecosystem.config.js` for PM2
- [ ] Create `logs/` directory
- [ ] Test locally first
- [ ] Deploy to VPS
- [ ] Start with PM2
- [ ] Test from web UI

---

## 📚 References

**Existing Implementations:**
- OES Sync: `/home/louisdup/VF/vps/hostinger/qfield/integrated-server.js`
- OES Sync UI: `/home/louisdup/VF/vps/hostinger/qfield/public/index.html`
- Poles Sync: `/home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui/server.js`
- Poles Sync UI: `/home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui/public/index.html`

**Documentation:**
- QFieldCloud API: See `docs/database/QFIELDCLOUD_DATABASE_SCHEMA.md`
- OES Sync Details: `docs/oes-sync/OES_SYNC_MODULE_README.md`
- Poles Sync Details: `docs/poles-sync/POLES_MODULE_SPECIFICATION.md`
- Database Queries: `docs/database/USEFUL_DB_QUERIES.sql`

---

## 💡 Tips for Claude Agent

When creating a new module:

1. **Start with Purpose**: Clearly define what data needs to be synced and why
2. **Choose Port**: Pick unused port (3000=OES, 3001=Poles, 3002+ available)
3. **Copy Template**: Use existing module as template, don't start from scratch
4. **Test Incrementally**: Test backend → frontend → scripts → integration
5. **Follow Patterns**: Stick to established patterns for consistency
6. **Log Everything**: Add descriptive console.log statements
7. **Error Handling**: Wrap everything in try-catch with meaningful errors
8. **Real-Time Feedback**: Use SSE for user visibility during long operations

**Common Gotchas:**
- Don't forget to set `activeSyncProcess = null` on completion
- Always check if sync already running before starting new one
- Use `res.writableEnded` checks before writing to SSE stream
- Set proper MIME types for SSE (`text/event-stream`)
- Clear keepAlive interval on process completion
- Make bash scripts executable with `chmod +x`

---

*Created: 2025-11-26*
*For: Claude Code agents creating new sync modules*
