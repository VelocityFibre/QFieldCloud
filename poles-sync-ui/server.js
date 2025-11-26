#!/usr/bin/env node
/**
 * Poles Sync Module - Web Server
 * Part of Poles Sync Module v1.0
 *
 * Express server providing web UI for poles synchronization
 * Runs independently on port 3001
 */

const express = require('express');
const { Pool } = require('pg');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 3001;

// Database configuration
const pool = new Pool({
    host: process.env.DB_HOST || 'ep-late-cake-a8xp8sl0-pooler.eastus2.azure.neon.tech',
    port: process.env.DB_PORT || 5432,
    database: process.env.DB_NAME || 'neondb',
    user: process.env.DB_USER || 'neondb_owner',
    password: process.env.DB_PASSWORD || 'npg_ZmS1lhvnx9HW',
    ssl: {
        rejectUnauthorized: false
    }
});

// Middleware
app.use(express.json());
app.use(express.static('public'));

// Paths
const SCRIPTS_DIR = path.join(__dirname, 'scripts');
const DATA_DIR = path.join(__dirname, 'data');

// Ensure data directory exists
if (!fs.existsSync(DATA_DIR)) {
    fs.mkdirSync(DATA_DIR, { recursive: true });
}

// Track active sync processes
let activeSyncProcess = null;

/**
 * API: Get all projects (for dropdown)
 */
app.get('/api/projects', async (req, res) => {
    try {
        const result = await pool.query(`
            SELECT
                id,
                name,
                owner_id,
                created_at
            FROM core_project
            ORDER BY name
        `);

        res.json({
            success: true,
            projects: result.rows
        });
    } catch (error) {
        console.error('Error fetching projects:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

/**
 * API: Get sync status
 */
app.get('/api/sync-status', (req, res) => {
    res.json({
        success: true,
        isRunning: activeSyncProcess !== null,
        processId: activeSyncProcess ? activeSyncProcess.pid : null
    });
});

/**
 * API: Start poles sync
 */
app.post('/api/sync', (req, res) => {
    const { projectId } = req.body;

    if (!projectId) {
        return res.status(400).json({
            success: false,
            error: 'Project ID is required'
        });
    }

    // Check if sync already running
    if (activeSyncProcess) {
        return res.status(409).json({
            success: false,
            error: 'Sync already in progress'
        });
    }

    // Start sync process
    const syncProcess = spawn('bash', [
        path.join(__dirname, 'sync-wrapper.sh'),
        projectId
    ]);

    activeSyncProcess = syncProcess;

    let output = '';
    let errorOutput = '';

    syncProcess.stdout.on('data', (data) => {
        output += data.toString();
        console.log(data.toString());
    });

    syncProcess.stderr.on('data', (data) => {
        errorOutput += data.toString();
        console.error(data.toString());
    });

    syncProcess.on('close', (code) => {
        activeSyncProcess = null;

        if (code === 0) {
            console.log('Sync completed successfully');
        } else {
            console.error(`Sync failed with code ${code}`);
        }
    });

    res.json({
        success: true,
        message: 'Sync started',
        processId: syncProcess.pid
    });
});

/**
 * API: Get extraction statistics
 */
app.get('/api/stats', async (req, res) => {
    try {
        const summaryFile = path.join(DATA_DIR, 'poles_combined_latest.json');

        if (!fs.existsSync(summaryFile)) {
            return res.json({
                success: true,
                stats: null,
                message: 'No extraction data available yet. Run sync first.'
            });
        }

        const summaryData = JSON.parse(fs.readFileSync(summaryFile, 'utf-8'));

        res.json({
            success: true,
            stats: summaryData.metadata
        });
    } catch (error) {
        console.error('Error reading stats:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

/**
 * API: Get Home projects count
 */
app.get('/api/home-projects-count', async (req, res) => {
    try {
        const result = await pool.query(`
            SELECT COUNT(*) as count
            FROM core_project
            WHERE name ILIKE '%Home%'
        `);

        res.json({
            success: true,
            count: parseInt(result.rows[0].count)
        });
    } catch (error) {
        console.error('Error counting Home projects:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

/**
 * Health check endpoint
 */
app.get('/health', (req, res) => {
    res.json({
        success: true,
        service: 'poles-sync-ui',
        version: '1.0.0',
        port: PORT,
        timestamp: new Date().toISOString()
    });
});

/**
 * Start server
 */
app.listen(PORT, '0.0.0.0', () => {
    console.log('='.repeat(80));
    console.log('🚀 Poles Sync Module - Web Server v1.0');
    console.log('='.repeat(80));
    console.log();
    console.log(`✅ Server running on port ${PORT}`);
    console.log(`   Local:   http://localhost:${PORT}`);
    console.log(`   Network: http://72.61.166.168:${PORT}`);
    console.log();
    console.log('📊 Database:', process.env.DB_NAME || 'neondb');
    console.log('📁 Data directory:', DATA_DIR);
    console.log('📜 Scripts directory:', SCRIPTS_DIR);
    console.log();
    console.log('='.repeat(80));
});

// Graceful shutdown
process.on('SIGINT', () => {
    console.log('\n🛑 Shutting down gracefully...');

    if (activeSyncProcess) {
        console.log('⏹️ Killing active sync process...');
        activeSyncProcess.kill();
    }

    pool.end(() => {
        console.log('✅ Database pool closed');
        process.exit(0);
    });
});
