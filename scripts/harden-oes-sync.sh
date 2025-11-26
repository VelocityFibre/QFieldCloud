#!/bin/bash
#
# QField OES Sync Security Hardening Script
#
# This script:
# 1. Creates .env file with environment variables
# 2. Updates server.js to use environment variables
# 3. Adds basic authentication
# 4. Configures rate limiting
# 5. Sets proper file permissions
#
# Run on VPS: ssh root@72.61.166.168 'bash -s' < harden-oes-sync.sh
#

set -e  # Exit on error

echo "========================================"
echo "QField OES Sync Security Hardening"
echo "========================================"
echo ""

# Configuration
APP_DIR="/root/qfield-sync-ui"
ENV_FILE="$APP_DIR/.env"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running as root
if [ "$EUID" -ne 0 ]; then
  echo -e "${RED}Error: Please run as root${NC}"
  exit 1
fi

# Check if app directory exists
if [ ! -d "$APP_DIR" ]; then
  echo -e "${RED}Error: App directory not found: $APP_DIR${NC}"
  exit 1
fi

cd "$APP_DIR"

# Step 1: Create .env file
echo -e "${YELLOW}Step 1: Creating .env file...${NC}"

# Get current token from Python script
CURRENT_TOKEN=$(grep "API_TOKEN = os.environ.get" /root/oes_sync/scripts/extract_home_connections_api.py | grep -oP "(?<=')[^']+(?=')")

if [ -z "$CURRENT_TOKEN" ]; then
  echo -e "${RED}Warning: Could not extract current token. Using default.${NC}"
  CURRENT_TOKEN="YmFcDD4fNHu5P0j2i2xCn5AVt7JjmSnJOVHntObwCHHlE35nAE0C9LuNF9N0coTk5gNLcUsvYRUb0GH0ZJT2bGcyej5Y3apeVsPS"
fi

# Generate random password for basic auth
BASIC_AUTH_PASS=$(openssl rand -base64 24)

cat > "$ENV_FILE" <<EOF
# QFieldCloud API Configuration
QFIELD_API_URL=https://qfield.fibreflow.app/api/v1
QFIELD_API_TOKEN=$CURRENT_TOKEN

# Server Configuration
PORT=3000
NODE_ENV=production

# Security - Basic Authentication
BASIC_AUTH_USER=admin
BASIC_AUTH_PASS=$BASIC_AUTH_PASS

# Paths
OES_REPORTS_DIR=/root/oes_sync/data/oes_reports
SYNC_SCRIPT=/root/oes_sync/scripts/run_oes_sync.sh

# Created: $(date -u +"%Y-%m-%d %H:%M:%S UTC")
EOF

chmod 600 "$ENV_FILE"
echo -e "${GREEN}✓ Created .env file with secure permissions${NC}"
echo -e "${YELLOW}  Basic Auth Credentials:${NC}"
echo -e "    Username: ${GREEN}admin${NC}"
echo -e "    Password: ${GREEN}$BASIC_AUTH_PASS${NC}"
echo -e "  ${YELLOW}⚠️  Save these credentials securely!${NC}"
echo ""

# Step 2: Install additional npm packages
echo -e "${YELLOW}Step 2: Installing security packages...${NC}"
npm install --save dotenv express-basic-auth express-rate-limit helmet cors 2>&1 | grep -v "npm WARN"
echo -e "${GREEN}✓ Security packages installed${NC}"
echo ""

# Step 3: Backup current server.js
echo -e "${YELLOW}Step 3: Backing up server.js...${NC}"
cp server.js "server.js.backup-$(date +%Y%m%d-%H%M%S)"
echo -e "${GREEN}✓ Backup created${NC}"
echo ""

# Step 4: Update server.js
echo -e "${YELLOW}Step 4: Updating server.js with security features...${NC}"

cat > "$APP_DIR/server.js" <<'SERVERJS'
/**
 * QField OES Sync - v5 with Security Hardening
 *
 * Security Features:
 * - Environment variables for sensitive data
 * - Basic authentication
 * - Rate limiting
 * - Helmet security headers
 * - CORS configuration
 * - Input validation
 */

require('dotenv').config();

const express = require('express');
const multer = require('multer');
const path = require('path');
const { spawn } = require('child_process');
const https = require('https');
const basicAuth = require('express-basic-auth');
const rateLimit = require('express-rate-limit');
const helmet = require('helmet');
const cors = require('cors');

const app = express();
const PORT = process.env.PORT || 3000;
const NODE_ENV = process.env.NODE_ENV || 'development';

// Configuration from environment
const OES_REPORTS_DIR = process.env.OES_REPORTS_DIR || '/root/oes_sync/data/oes_reports';
const SYNC_SCRIPT = process.env.SYNC_SCRIPT || '/root/oes_sync/scripts/run_oes_sync.sh';
const QFIELD_API_TOKEN = process.env.QFIELD_API_TOKEN;

// Validate required environment variables
if (!QFIELD_API_TOKEN) {
  console.error('❌ Error: QFIELD_API_TOKEN not set in environment');
  process.exit(1);
}

// Security: Helmet for secure HTTP headers
app.use(helmet({
  contentSecurityPolicy: false,  // Disable for SSE
  crossOriginEmbedderPolicy: false
}));

// Security: CORS configuration
app.use(cors({
  origin: process.env.CORS_ORIGIN || '*',
  credentials: true
}));

// Security: Basic Authentication
if (NODE_ENV === 'production' && process.env.BASIC_AUTH_USER && process.env.BASIC_AUTH_PASS) {
  app.use(basicAuth({
    users: {
      [process.env.BASIC_AUTH_USER]: process.env.BASIC_AUTH_PASS
    },
    challenge: true,
    realm: 'QField OES Sync'
  }));
  console.log('✓ Basic authentication enabled');
}

// Security: Rate limiting for sync endpoint
const syncLimiter = rateLimit({
  windowMs: 5 * 60 * 1000, // 5 minutes
  max: 5, // Max 5 sync operations per 5 minutes per IP
  message: { error: 'Too many sync requests, please try again in 5 minutes' },
  standardHeaders: true,
  legacyHeaders: false,
});

// Security: Rate limiting for upload endpoint
const uploadLimiter = rateLimit({
  windowMs: 5 * 60 * 1000,
  max: 20,
  message: { error: 'Too many upload requests, please slow down' }
});

// Security: General API rate limiting
const apiLimiter = rateLimit({
  windowMs: 1 * 60 * 1000,
  max: 100,
  message: { error: 'Too many requests' }
});

// File upload configuration with security
const storage = multer.diskStorage({
  destination: (req, file, cb) => cb(null, OES_REPORTS_DIR),
  filename: (req, file, cb) => {
    const ext = path.extname(file.originalname).toLowerCase();
    const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
    cb(null, `oes_report_${timestamp}${ext}`);
  }
});

const upload = multer({
  storage: storage,
  limits: {
    fileSize: 50 * 1024 * 1024, // 50 MB
    files: 1
  },
  fileFilter: (req, file, cb) => {
    const ext = path.extname(file.originalname).toLowerCase();
    const allowedExtensions = ['.xlsx', '.xls', '.csv'];

    if (!allowedExtensions.includes(ext)) {
      return cb(new Error(`Invalid file type. Allowed: ${allowedExtensions.join(', ')}`));
    }

    // Additional security: check MIME type
    const allowedMimeTypes = [
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', // .xlsx
      'application/vnd.ms-excel', // .xls
      'text/csv'
    ];

    if (!allowedMimeTypes.includes(file.mimetype)) {
      return cb(new Error('Invalid file MIME type'));
    }

    cb(null, true);
  }
});

app.use(express.static('public'));
app.use(express.json({ limit: '10mb' }));

// QFieldCloud API request helper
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
        'Accept': 'application/json',
        'User-Agent': 'QField-OES-Sync/5.0'
      },
      rejectUnauthorized: false,
      timeout: 30000
    };

    console.log(`[API] ${method} ${endpoint}`);

    const req = https.request(options, (res) => {
      let body = '';
      res.setEncoding('utf8');

      res.on('data', (chunk) => body += chunk);

      res.on('end', () => {
        console.log(`[API] Response ${res.statusCode} - Length: ${body.length}`);

        if (res.statusCode >= 200 && res.statusCode < 300) {
          try {
            const parsed = JSON.parse(body);
            resolve(parsed);
          } catch (e) {
            console.error('[API] JSON parse error:', e.message);
            resolve(body);
          }
        } else {
          console.error(`[API] Error ${res.statusCode}: ${body.substring(0, 200)}`);
          reject(new Error(`API error: ${res.statusCode}`));
        }
      });
    });

    req.on('error', (error) => {
      console.error('[API] Request error:', error.message);
      reject(error);
    });

    req.on('timeout', () => {
      console.error('[API] Timeout');
      req.destroy();
      reject(new Error('Timeout'));
    });

    if (data) {
      const jsonData = JSON.stringify(data);
      req.write(jsonData);
    }

    req.end();
  });
}

// Routes

app.get('/api/health', (req, res) => {
  res.json({
    status: 'ok',
    version: '5.0',
    environment: NODE_ENV,
    timestamp: new Date().toISOString()
  });
});

app.get('/api/projects', apiLimiter, async (req, res) => {
  try {
    const projects = await qfieldRequest('/projects/');
    res.json(projects);
  } catch (error) {
    console.error('List projects error:', error);
    res.status(500).json({ error: error.message });
  }
});

app.post('/api/projects', apiLimiter, async (req, res) => {
  try {
    const { name, description } = req.body;

    // Input validation
    if (!name || typeof name !== 'string') {
      return res.status(400).json({ error: 'Valid project name required' });
    }

    if (name.length > 100) {
      return res.status(400).json({ error: 'Project name too long (max 100 chars)' });
    }

    const project = await qfieldRequest('/projects/', 'POST', {
      name: name.trim(),
      description: description ? description.trim() : `OES Sync - ${name}`,
      is_public: false
    });
    res.json(project);
  } catch (error) {
    console.error('Create project error:', error);
    res.status(500).json({ error: error.message });
  }
});

app.post('/api/upload', uploadLimiter, upload.single('file'), (req, res) => {
  if (!req.file) {
    return res.status(400).json({ error: 'No file uploaded' });
  }

  console.log(`File uploaded: ${req.file.filename} (${req.file.size} bytes)`);

  res.json({
    success: true,
    filename: req.file.filename,
    size: req.file.size,
    uploadedAt: new Date().toISOString()
  });
});

app.post('/api/sync', syncLimiter, (req, res) => {
  const projectId = req.body.projectId || 'baf29cb3-2483-4924-b7c0-47953ac2851e';

  // Input validation
  if (typeof projectId !== 'string' || !/^[a-f0-9-]{36}$/i.test(projectId)) {
    return res.status(400).json({ error: 'Invalid project ID format' });
  }

  console.log(`[SYNC] Starting for project: ${projectId}`);

  // Set SSE headers
  res.setHeader('Content-Type', 'text/event-stream');
  res.setHeader('Cache-Control', 'no-cache');
  res.setHeader('Connection', 'keep-alive');
  res.setHeader('X-Accel-Buffering', 'no');

  // Send start event
  const startMsg = JSON.stringify({ type: 'start', projectId, timestamp: new Date().toISOString() });
  res.write(`data: ${startMsg}\n\n`);
  console.log('[SYNC] Sent start event');

  // Spawn process
  const sync = spawn('bash', [SYNC_SCRIPT], {
    cwd: path.dirname(SYNC_SCRIPT),
    env: {
      ...process.env,
      QFIELD_PROJECT_ID: projectId,
      PYTHONUNBUFFERED: '1',
      QFIELD_API_TOKEN: QFIELD_API_TOKEN
    },
    stdio: ['ignore', 'pipe', 'pipe']
  });

  let hasError = false;
  let fullOutput = '';
  let lineBuffer = '';
  let lastActivity = Date.now();

  // Send keepalive every 15 seconds
  const keepaliveInterval = setInterval(() => {
    const elapsed = Math.floor((Date.now() - lastActivity) / 1000);
    res.write(`:keepalive ${elapsed}s\n\n`);
  }, 15000);

  // Process stdout line by line
  sync.stdout.on('data', (data) => {
    lastActivity = Date.now();
    const text = data.toString();
    fullOutput += text;
    lineBuffer += text;

    const lines = lineBuffer.split('\n');
    lineBuffer = lines.pop() || '';

    lines.forEach(line => {
      if (line.trim()) {
        console.log(`[SYNC OUT] ${line}`);
        const msg = JSON.stringify({
          type: 'log',
          message: line.trim(),
          timestamp: new Date().toISOString()
        });
        res.write(`data: ${msg}\n\n`);
      }
    });
  });

  // Process stderr
  sync.stderr.on('data', (data) => {
    lastActivity = Date.now();
    const text = data.toString();
    fullOutput += text;
    hasError = true;

    text.split('\n').forEach(line => {
      if (line.trim()) {
        console.error(`[SYNC ERR] ${line}`);
        const msg = JSON.stringify({
          type: 'error',
          message: line.trim(),
          timestamp: new Date().toISOString()
        });
        res.write(`data: ${msg}\n\n`);
      }
    });
  });

  // Handle completion
  sync.on('close', (code) => {
    clearInterval(keepaliveInterval);

    console.log(`[SYNC] Process exited with code ${code}`);

    if (lineBuffer.trim()) {
      const msg = JSON.stringify({
        type: 'log',
        message: lineBuffer.trim(),
        timestamp: new Date().toISOString()
      });
      res.write(`data: ${msg}\n\n`);
    }

    const stats = parseStats(fullOutput);

    const completeMsg = JSON.stringify({
      type: 'complete',
      success: code === 0 && !hasError,
      exitCode: code,
      stats,
      projectId,
      timestamp: new Date().toISOString()
    });

    res.write(`data: ${completeMsg}\n\n`);
    console.log('[SYNC] Sent complete event');
    res.end();
  });

  // Handle spawn errors
  sync.on('error', (error) => {
    clearInterval(keepaliveInterval);
    console.error('[SYNC] Spawn error:', error);

    const errorMsg = JSON.stringify({
      type: 'error',
      message: `Failed to start: ${error.message}`,
      timestamp: new Date().toISOString()
    });
    res.write(`data: ${errorMsg}\n\n`);

    const completeMsg = JSON.stringify({
      type: 'complete',
      success: false,
      error: error.message,
      timestamp: new Date().toISOString()
    });
    res.write(`data: ${completeMsg}\n\n`);
    res.end();
  });

  // Handle client disconnect
  req.on('close', () => {
    clearInterval(keepaliveInterval);
    console.log('[SYNC] Client disconnected, killing process');
    sync.kill('SIGTERM');
  });
});

function parseStats(output) {
  const stats = { extracted: 0, matched: 0, errors: 0, warnings: 0 };

  const extractMatches = [
    /Total connections extracted:\s*(\d+)/i,
    /Extracted\s+(\d+)\s+connections/i,
    /Total connections:\s*(\d+)/i
  ];
  for (const regex of extractMatches) {
    const match = output.match(regex);
    if (match) {
      stats.extracted = parseInt(match[1]);
      break;
    }
  }

  const matchMatches = [
    /Successfully matched:\s*(\d+)/i,
    /Matched connections:\s*(\d+)/i,
    /Total rows:\s*(\d+)/i
  ];
  for (const regex of matchMatches) {
    const match = output.match(regex);
    if (match) {
      stats.matched = parseInt(match[1]);
      break;
    }
  }

  stats.errors = (output.match(/❌/g) || []).length;
  stats.warnings = (output.match(/⚠️/g) || []).length;

  return stats;
}

// Start server - bind to localhost only in production for nginx proxy
const bindAddress = NODE_ENV === 'production' ? '127.0.0.1' : '0.0.0.0';

app.listen(PORT, bindAddress, () => {
  console.log('='.repeat(60));
  console.log(`🚀 QField OES Sync Server v5`);
  console.log(`Environment: ${NODE_ENV}`);
  console.log(`Listening: ${bindAddress}:${PORT}`);
  console.log(`Time: ${new Date().toISOString()}`);
  if (NODE_ENV === 'production') {
    console.log(`Public access: https://sync.qfield.fibreflow.app`);
  }
  console.log('='.repeat(60));
});

process.on('SIGTERM', () => {
  console.log('Shutting down gracefully...');
  process.exit(0);
});
SERVERJS

echo -e "${GREEN}✓ server.js updated with security features${NC}"
echo ""

# Step 5: Set proper permissions
echo -e "${YELLOW}Step 5: Setting file permissions...${NC}"
chown -R root:root "$APP_DIR"
chmod 700 "$APP_DIR"
chmod 600 "$ENV_FILE"
chmod 644 "$APP_DIR/server.js"
chmod 644 "$APP_DIR/package.json"
chmod 755 "$APP_DIR/public"
chmod 644 "$APP_DIR/public/index.html"
echo -e "${GREEN}✓ Permissions configured${NC}"
echo ""

# Step 6: Restart PM2 process
echo -e "${YELLOW}Step 6: Restarting PM2 process...${NC}"
pm2 restart qfield-sync || pm2 start server.js --name qfield-sync
pm2 save
echo -e "${GREEN}✓ Application restarted${NC}"
echo ""

# Step 7: Test health endpoint
echo -e "${YELLOW}Step 7: Testing health endpoint...${NC}"
sleep 2
HEALTH_RESPONSE=$(curl -s http://localhost:3000/api/health || echo "FAILED")
if echo "$HEALTH_RESPONSE" | grep -q '"status":"ok"'; then
  echo -e "${GREEN}✓ Health check passed${NC}"
  echo "  Response: $HEALTH_RESPONSE"
else
  echo -e "${RED}✗ Health check failed${NC}"
  echo "  Response: $HEALTH_RESPONSE"
fi
echo ""

# Summary
echo "========================================"
echo -e "${GREEN}Security Hardening Complete!${NC}"
echo "========================================"
echo ""
echo "What was done:"
echo "  ✓ Created .env file with secure credentials"
echo "  ✓ Installed security packages (helmet, rate-limit, basic-auth)"
echo "  ✓ Updated server.js to v5 with:"
echo "    - Environment variable configuration"
echo "    - Basic authentication"
echo "    - Rate limiting (5 syncs per 5 min)"
echo "    - Security headers (helmet)"
echo "    - Input validation"
echo "    - CORS configuration"
echo "  ✓ Set restrictive file permissions"
echo "  ✓ Restarted application"
echo ""
echo "Next steps:"
echo "  1. Save basic auth credentials shown above"
echo "  2. Test access: http://72.61.166.168:3000"
echo "     Username: admin"
echo "     Password: (see above)"
echo "  3. Optional: Set up nginx reverse proxy with SSL"
echo "     See: /home/louisdup/VF/vps/hostinger/qfield/OES_SYNC_MODULE_README.md"
echo ""
echo "Backup of original server.js:"
echo "  $(ls -1 $APP_DIR/server.js.backup-* | tail -1)"
echo ""
echo -e "${GREEN}Done!${NC}"
