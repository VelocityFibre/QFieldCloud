# CRITICAL INSTRUCTIONS FOR CLAUDE

## ❌ DO NOT TOUCH

**NEVER** edit or restart these:
- `/home/louisdup/VF/Apps/FF_React/next.config.js`
- Any Next.js processes
- Port 3000 application (whatever it is)

## ✅ WORKING SETUP (Before I Broke It)

**Port 3000:** http://72.61.166.168:3000 - WAS WORKING
- Find what was running here BEFORE touching anything
- DO NOT assume it's Next.js
- DO NOT restart it without confirmation

**Port 3001:** Poles Sync Module
- Currently running via PM2
- Works locally: http://localhost:3001
- Blocked externally by Hostinger firewall

## 🎯 TASK: Add Poles Sync to Existing Working Setup

1. Find the ACTUAL server running on port 3000
2. Add Poles Sync as a page/route to that EXISTING server
3. Don't create new ports - use the working port 3000

## 📋 Next Steps

1. Check PM2 for what's running
2. Check systemd services
3. Find the actual Express/Node server
4. Add Poles UI to that server
