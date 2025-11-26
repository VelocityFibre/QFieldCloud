/**
 * PM2 Ecosystem Configuration
 * Poles Sync Module v1.0
 */

module.exports = {
  apps: [{
    name: 'poles-sync',
    script: './server.js',
    cwd: '/home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui',
    instances: 1,
    autorestart: true,
    watch: false,
    max_memory_restart: '500M',
    env: {
      NODE_ENV: 'production',
      PORT: 3001
    },
    error_file: './logs/error.log',
    out_file: './logs/output.log',
    log_file: './logs/combined.log',
    time: true,
    merge_logs: true,
    log_date_format: 'YYYY-MM-DD HH:mm:ss Z'
  }]
};
