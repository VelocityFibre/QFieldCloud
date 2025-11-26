#!/usr/bin/env node
/**
 * QField Sync Module - Integrated Server
 * Combines OES Sync and Poles Sync into single server
 *
 * Routes:
 * - /              -> OES Sync UI
 * - /poles         -> Poles Sync UI
 * - /api/oes/*     -> OES Sync API
 * - /api/poles/*   -> Poles Sync API
 */

require('dotenv').config();

const express = require('express');
const multer = require('multer');
const path = require('path');
const { spawn } = require('child_process');
const https = require('https');
const { Pool } = require('pg');
const fs = require('fs');

const app = express();
const PORT = process.env.PORT || 3000;

// ====================================================================
// OES SYNC CONFIGURATION
// ====================================================================

const OES_REPORTS_DIR = process.env.OES_REPORTS_DIR || '/root/oes_sync/data/oes_reports';
const OES_SYNC_SCRIPT = process.env.SYNC_SCRIPT || '/root/oes_sync/scripts/run_oes_sync.sh';
const QFIELD_API_TOKEN = process.env.QFIELD_API_TOKEN;

const oesStorage = multer.diskStorage({
  destination: (req, file, cb) => cb(null, OES_REPORTS_DIR),
  filename: (req, file, cb) => {
    const ext = path.extname(file.originalname).toLowerCase();
    cb(null, `oes_report_latest${ext}`);
  }
});

const oesUpload = multer({
  storage: oesStorage,
  limits: { fileSize: 50 * 1024 * 1024 },
  fileFilter: (req, file, cb) => {
    const ext = path.extname(file.originalname).toLowerCase();
    cb(null, ['.xlsx', '.xls', '.csv'].includes(ext));
  }
});

// ====================================================================
// POLES SYNC CONFIGURATION
// ====================================================================

const POLES_SCRIPTS_DIR = process.env.POLES_SCRIPTS_DIR || '/root/poles_sync/scripts';
const POLES_DATA_DIR = process.env.POLES_DATA_DIR || '/root/poles_sync/data';

// ====================================================================
// MARKETING SYNC CONFIGURATION
// ====================================================================

const MARKETING_SCRIPTS_DIR = process.env.MARKETING_SCRIPTS_DIR || '/root/marketing_sync/scripts';
const MARKETING_DATA_DIR = process.env.MARKETING_DATA_DIR || '/root/marketing_sync/data';

// Ensure poles data directory exists
if (!fs.existsSync(POLES_DATA_DIR)) {
    fs.mkdirSync(POLES_DATA_DIR, { recursive: true });
}

// Ensure marketing data directory exists
if (!fs.existsSync(MARKETING_DATA_DIR)) {
    fs.mkdirSync(MARKETING_DATA_DIR, { recursive: true });
}

// Neon Database pool for Poles sync
const polesDbPool = new Pool({
    host: process.env.POLES_DB_HOST || 'ep-late-cake-a8xp8sl0-pooler.eastus2.azure.neon.tech',
    port: process.env.POLES_DB_PORT || 5432,
    database: process.env.POLES_DB_NAME || 'neondb',
    user: process.env.POLES_DB_USER || 'neondb_owner',
    password: process.env.POLES_DB_PASSWORD || 'npg_ZmS1lhvnx9HW',
    ssl: {
        rejectUnauthorized: false
    }
});

// Track active processes
let activeOesSyncProcess = null;
let activePolesSyncProcess = null;
let activeMarketingSyncProcess = null;

// ====================================================================
// MIDDLEWARE
// ====================================================================

app.use(express.json());
app.use(express.static('public')); // OES Sync UI (index.html)

// ====================================================================
// HELPER FUNCTIONS - OES SYNC
// ====================================================================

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

    const req = https.request(options, (res) => {
      let body = '';
      res.on('data', chunk => body += chunk);
      res.on('end', () => {
        if (res.statusCode >= 400) {
          console.error(`[API] Error ${res.statusCode}: ${body}`);
          return reject(new Error(`API error: ${res.statusCode}`));
        }
        try {
          resolve(JSON.parse(body));
        } catch (e) {
          resolve(body);
        }
      });
    });

    req.on('error', reject);
    if (data) req.write(JSON.stringify(data));
    req.end();
  });
}

// ====================================================================
// ROUTES - OES SYNC UI
// ====================================================================

app.get('/', (req, res) => {
    res.sendFile(path.join(__dirname, 'public', 'index.html'));
});

// ====================================================================
// ROUTES - POLES SYNC UI
// ====================================================================

app.get('/poles', (req, res) => {
    res.sendFile(path.join(__dirname, 'public', 'poles.html'));
});

// ====================================================================
// ROUTES - MARKETING SYNC UI
// ====================================================================

app.get('/marketing', (req, res) => {
    res.sendFile(path.join(__dirname, 'public', 'marketing.html'));
});

// ====================================================================
// API ROUTES - OES SYNC
// ====================================================================

app.get('/api/health', (req, res) => {
  res.json({
    success: true,
    service: 'qfield-sync-integrated',
    version: '5.0',
    modules: ['oes-sync', 'poles-sync'],
    timestamp: new Date().toISOString()
  });
});

app.get('/api/projects', async (req, res) => {
  try {
    const projects = await qfieldRequest('/projects/');
    res.json(projects);
  } catch (error) {
    console.error('List projects error:', error);
    res.status(500).json({ error: error.message });
  }
});

app.post('/api/create-project', async (req, res) => {
  try {
    const project = await qfieldRequest('/projects/', 'POST', req.body);
    res.json(project);
  } catch (error) {
    console.error('Create project error:', error);
    res.status(500).json({ error: error.message });
  }
});

app.post('/api/upload', oesUpload.single('oesFile'), (req, res) => {
  if (!req.file) {
    return res.status(400).json({ error: 'No file uploaded' });
  }
  console.log('[UPLOAD] OES file uploaded:', req.file.filename);
  res.json({
    success: true,
    message: 'File uploaded successfully',
    filename: req.file.filename
  });
});

app.post('/api/sync', (req, res) => {
  const { projectId } = req.body;

  if (!projectId) {
    return res.status(400).json({ error: 'Project ID required' });
  }

  if (activeOesSyncProcess) {
    return res.status(409).json({ error: 'Sync already in progress' });
  }

  console.log(`[SYNC] Starting OES sync for project: ${projectId}`);

  res.setHeader('Content-Type', 'text/event-stream');
  res.setHeader('Cache-Control', 'no-cache');
  res.setHeader('Connection', 'keep-alive');

  const sendEvent = (type, data) => {
    if (!res.writableEnded) {
      res.write(`event: ${type}\ndata: ${JSON.stringify(data)}\n\n`);
    }
  };

  const keepAlive = setInterval(() => {
    if (!res.writableEnded) {
      res.write(':keepalive\n\n');
    }
  }, 15000);

  const syncProcess = spawn(OES_SYNC_SCRIPT, {
    env: { ...process.env, QFIELD_PROJECT_ID: projectId },
    shell: true
  });

  activeOesSyncProcess = syncProcess;

  let output = '';
  let hasError = false;

  syncProcess.stdout.on('data', (data) => {
    const text = data.toString();
    output += text;
    console.log('[SYNC OUT]', text.trim());
    sendEvent('log', { message: text });
  });

  syncProcess.stderr.on('data', (data) => {
    const text = data.toString();
    console.error('[SYNC ERR]', text.trim());
    sendEvent('error', { message: text });
    hasError = true;
  });

  syncProcess.on('close', (code) => {
    clearInterval(keepAlive);
    activeOesSyncProcess = null;

    console.log(`[SYNC] Process exited with code ${code}`);
    console.log(`[SYNC] Output length: ${output.length} chars`);
    console.log(`[SYNC] Has error: ${hasError}`);

    const stats = extractStatsFromOutput(output);
    console.log(`[SYNC] Stats:`, stats);

    sendEvent('complete', {
      success: code === 0 && !hasError,
      code,
      stats,
      message: code === 0 ? 'Sync completed successfully' : 'Sync failed'
    });

    setTimeout(() => {
      if (!res.writableEnded) {
        res.end();
      }
    }, 500);
  });

  res.on('close', () => {
    clearInterval(keepAlive);
    console.log('[SYNC] Client disconnected');
    if (syncProcess && !syncProcess.killed) {
      console.log('[SYNC] Process still running after disconnect');
    }
  });
});

function extractStatsFromOutput(output) {
  const stats = { extracted: 0, matched: 0, errors: 0, warnings: 0 };

  const extractedMatch = output.match(/Extracted\s+(\d+)\s+connections/i);
  if (extractedMatch) stats.extracted = parseInt(extractedMatch[1]);

  const matchedMatch = output.match(/Matched\s+(\d+)\s+connections/i);
  if (matchedMatch) stats.matched = parseInt(matchedMatch[1]);

  const errorMatches = output.match(/ERROR/gi);
  if (errorMatches) stats.errors = errorMatches.length;

  const warnMatches = output.match(/WARNING/gi);
  if (warnMatches) stats.warnings = warnMatches.length;

  return stats;
}

// ====================================================================
// API ROUTES - POLES SYNC
// ====================================================================

// Use QFieldCloud API for projects (same as OES Sync)
app.get('/api/poles/projects', async (req, res) => {
    try {
        console.log('[POLES] Fetching projects from QFieldCloud API');
        const projects = await qfieldRequest('/projects/');

        res.json({
            success: true,
            projects: projects
        });
    } catch (error) {
        console.error('[POLES] Error fetching projects:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

app.get('/api/poles/home-projects-count', async (req, res) => {
    try {
        const result = await polesDbPool.query(`
            SELECT COUNT(*) as count
            FROM core_project
            WHERE name ILIKE '%Home%'
        `);

        res.json({
            success: true,
            count: parseInt(result.rows[0].count)
        });
    } catch (error) {
        console.error('[POLES] Error counting Home projects:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

app.get('/api/poles/sync-status', (req, res) => {
    res.json({
        success: true,
        isRunning: activePolesSyncProcess !== null,
        processId: activePolesSyncProcess ? activePolesSyncProcess.pid : null
    });
});

app.post('/api/poles/sync', (req, res) => {
    const { projectId } = req.body;

    if (!projectId) {
        return res.status(400).json({
            success: false,
            error: 'Project ID is required'
        });
    }

    if (activePolesSyncProcess) {
        return res.status(409).json({
            success: false,
            error: 'Poles sync already in progress'
        });
    }

    console.log(`[POLES] Starting sync for project: ${projectId}`);

    res.setHeader('Content-Type', 'text/event-stream');
    res.setHeader('Cache-Control', 'no-cache');
    res.setHeader('Connection', 'keep-alive');

    const sendEvent = (type, data) => {
        if (!res.writableEnded) {
            res.write(`event: ${type}\ndata: ${JSON.stringify(data)}\n\n`);
        }
    };

    const keepAlive = setInterval(() => {
        if (!res.writableEnded) {
            res.write(':keepalive\n\n');
        }
    }, 15000);

    const wrapperScript = path.join(POLES_SCRIPTS_DIR, 'sync-wrapper.sh');

    const syncProcess = spawn(wrapperScript, [projectId], {
        cwd: POLES_SCRIPTS_DIR,
        env: process.env
    });

    activePolesSyncProcess = syncProcess;

    let output = '';
    let hasError = false;

    syncProcess.stdout.on('data', (data) => {
        const text = data.toString();
        output += text;
        console.log('[POLES OUT]', text.trim());
        sendEvent('log', { message: text });
    });

    syncProcess.stderr.on('data', (data) => {
        const text = data.toString();
        console.error('[POLES ERR]', text.trim());
        sendEvent('error', { message: text });
        hasError = true;
    });

    syncProcess.on('close', (code) => {
        clearInterval(keepAlive);
        activePolesSyncProcess = null;

        console.log(`[POLES] Process exited with code ${code}`);

        sendEvent('complete', {
            success: code === 0 && !hasError,
            code,
            message: code === 0 ? 'Poles sync completed successfully' : 'Poles sync failed'
        });

        setTimeout(() => {
            if (!res.writableEnded) {
                res.end();
            }
        }, 500);
    });

    res.on('close', () => {
        clearInterval(keepAlive);
        console.log('[POLES] Client disconnected');
    });
});

// ====================================================================
// API ROUTES - MARKETING SYNC
// ====================================================================

app.get('/api/marketing/sync-status', (req, res) => {
    res.json({
        success: true,
        isRunning: activeMarketingSyncProcess !== null,
        processId: activeMarketingSyncProcess ? activeMarketingSyncProcess.pid : null
    });
});

app.get('/api/marketing/sync', (req, res) => {
    const { projectId, date } = req.query;

    if (!projectId || !date) {
        return res.status(400).json({
            success: false,
            error: 'Project ID and date are required'
        });
    }

    if (activeMarketingSyncProcess) {
        return res.status(409).json({
            success: false,
            error: 'Marketing sync already in progress'
        });
    }

    console.log(`[MARKETING] Starting sync for project: ${projectId}, date: ${date}`);

    res.setHeader('Content-Type', 'text/event-stream');
    res.setHeader('Cache-Control', 'no-cache');
    res.setHeader('Connection', 'keep-alive');

    const sendEvent = (type, data) => {
        if (!res.writableEnded) {
            res.write(`event: ${type}\ndata: ${JSON.stringify(data)}\n\n`);
        }
    };

    const keepAlive = setInterval(() => {
        if (!res.writableEnded) {
            res.write(':keepalive\n\n');
        }
    }, 15000);

    const wrapperScript = path.join(MARKETING_SCRIPTS_DIR, 'run_marketing_sync.sh');

    const syncProcess = spawn(wrapperScript, [projectId, date], {
        cwd: MARKETING_SCRIPTS_DIR,
        env: { ...process.env, QFIELD_PROJECT_ID: projectId, SYNC_DATE: date }
    });

    activeMarketingSyncProcess = syncProcess;

    let output = '';
    let hasError = false;

    syncProcess.stdout.on('data', (data) => {
        const text = data.toString();
        output += text;
        console.log('[MARKETING OUT]', text.trim());
        sendEvent('log', { message: text });
    });

    syncProcess.stderr.on('data', (data) => {
        const text = data.toString();
        // Only treat as error if it's not a warning
        if (!text.includes('Warning') && !text.includes('InsecureRequestWarning')) {
            console.error('[MARKETING ERR]', text.trim());
            sendEvent('error_message', { message: text });
            hasError = true;
        } else {
            console.log('[MARKETING WARN]', text.trim());
            // Still send to client but don't mark as error
            sendEvent('log', { message: text });
        }
    });

    syncProcess.on('close', (code) => {
        clearInterval(keepAlive);
        activeMarketingSyncProcess = null;

        console.log(`[MARKETING] Process exited with code ${code}`);

        const stats = extractMarketingStatsFromOutput(output);
        console.log(`[MARKETING] Stats:`, stats);

        sendEvent('complete', {
            success: code === 0 && !hasError,
            code,
            stats,
            message: code === 0 ? 'Marketing sync completed successfully' : 'Marketing sync failed'
        });

        setTimeout(() => {
            if (!res.writableEnded) {
                res.end();
            }
        }, 500);
    });

    res.on('close', () => {
        clearInterval(keepAlive);
        console.log('[MARKETING] Client disconnected');
    });
});

function extractMarketingStatsFromOutput(output) {
    const stats = { total: 0, valid: 0, withGps: 0, synced: 0 };

    // Extract from "✅ Total: 95 activations"
    const totalMatch = output.match(/✅\s*Total:\s*(\d+)\s*activations/i);
    if (totalMatch) stats.total = parseInt(totalMatch[1]);

    // Extract from "✅ Valid: 95 (all filtered for valid=true)"
    const validMatch = output.match(/✅\s*Valid:\s*(\d+)/i);
    if (validMatch) stats.valid = parseInt(validMatch[1]);

    // Extract from "✅ With GPS: 95 (all filtered for GPS data)"
    const gpsMatch = output.match(/✅\s*With GPS:\s*(\d+)/i);
    if (gpsMatch) stats.withGps = parseInt(gpsMatch[1]);

    // Extract from "Features: 95" or use total as synced if upload succeeded
    const featuresMatch = output.match(/Features:\s*(\d+)/i);
    if (featuresMatch) {
        stats.synced = parseInt(featuresMatch[1]);
    } else if (output.includes('✅ Upload successful!')) {
        stats.synced = stats.total;
    }

    return stats;
}

// ====================================================================
// SERVER START
// ====================================================================

app.listen(PORT, () => {
  console.log('============================================');
  console.log('QField Sync Module - Integrated Server');
  console.log('============================================');
  console.log(`Server running on port ${PORT}`);
  console.log('');
  console.log('Available modules:');
  console.log(`  - OES Sync:       http://72.61.166.168:${PORT}/`);
  console.log(`  - Poles Sync:     http://72.61.166.168:${PORT}/poles`);
  console.log(`  - Marketing Sync: http://72.61.166.168:${PORT}/marketing`);
  console.log('');
  console.log('API endpoints:');
  console.log(`  - Health:         GET  /api/health`);
  console.log(`  - OES Sync:       POST /api/sync`);
  console.log(`  - Poles Sync:     POST /api/poles/sync`);
  console.log(`  - Marketing Sync: GET  /api/marketing/sync`);
  console.log('============================================');
});
