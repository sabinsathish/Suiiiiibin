# Health Seva – Asterisk Docker Deployment Checklist

## Pre-Deployment Checklist

- [ ] Windows 10/11 with latest updates
- [ ] Docker Desktop installed (v4.0+)
- [ ] Project files downloaded/cloned
- [ ] Git Bash or PowerShell available
- [ ] 4GB+ free disk space
- [ ] 2GB+ free RAM

---

## File Structure Verification

Verify these files exist:

```
backend/
├── docker-compose.yml           ✓ Main orchestration file
├── main.py                      ✓ FastAPI app entry
├── config.py                    ✓ Configuration
├── requirements.txt             ✓ Python dependencies
├── database.py                  ✓ SQLite models
├── telephony.py                 ✓ Asterisk integration
├── docker-asterisk/
│   ├── conf/
│   │   ├── pjsip.conf          ✓ SIP endpoints
│   │   └── extensions.conf     ✓ IVR dialplan
│   ├── logs/                    (created by Docker)
│   ├── monitor/                 (call recordings)
│   ├── audio/                   (custom IVR prompts)
│   └── docker-asterisk-setup.md ✓ Additional docs
├── recordings/                  (storage for WAV files)
├── routes/
│   ├── asterisk.py             ✓ Asterisk webhooks
│   ├── calls.py                ✓ Call management
│   ├── auth.py                 ✓ Authentication
│   ├── webhooks.py             ✓ External webhooks
│   └── asha.py                 ✓ ASHA worker routes
├── services/
│   ├── asterisk_service.py     ✓ Routing logic
│   ├── call_service.py         ✓ Call operations
│   ├── recording_service.py    ✓ Recording management
│   └── asha_matcher.py         ✓ ASHA matching
└── websocket_manager.py         ✓ Real-time updates
```

---

## Step 1: Environment Preparation (5 min)

### Open PowerShell as Administrator
```powershell
# Windows Key + X → PowerShell (Admin)
# or: Start Menu → Type "PowerShell" → Run as Administrator
```

### Navigate to Project
```powershell
cd C:\Users\<YourUsername>\Downloads\demooo\backend
```

### Verify Docker is Running
```powershell
docker ps
```
If error: Start Docker Desktop from Start Menu.

---

## Step 2: Configure Environment Variables

Create `.env` file in `backend/` directory:

```powershell
# Using PowerShell
@"
DATABASE_URL=sqlite:////app/health_seva.db
ASTERISK_HOST=docker.for.win.localhost
ASTERISK_AMI_PORT=5038
ASTERISK_AMI_USER=healthseva
ASTERISK_AMI_SECRET=healthseva_ami_secret
FASTAPI_URL=http://localhost:8000
EMERGENCY_EXTENSION=5000
SIP_PASSWORD=1234
ADMIN_PHONE=9980878406
ADMIN_PASSWORD=admin123
JWT_SECRET=health-seva-dev-secret
JWT_EXPIRE_MINUTES=1440
CORS_ORIGINS=["http://localhost:3000","http://127.0.0.1:3000"]
"@ | Out-File -Encoding UTF8 .env
```

### Verify `.env` file created
```powershell
type .env
```

---

## Step 3: Create Required Directories

```powershell
# Create recording and log directories
mkdir -Force docker-asterisk\logs
mkdir -Force docker-asterisk\monitor
mkdir -Force docker-asterisk\audio
mkdir -Force recordings

# Set permissions (if needed)
icacls .\recordings /grant:r "Everyone:(F)" /t
icacls .\docker-asterisk\logs /grant:r "Everyone:(F)" /t
```

---

## Step 4: Verify Configuration Files

### Check pjsip.conf
```powershell
wc -l .\docker-asterisk\conf\pjsip.conf
# Should show ~150+ lines
```

Should contain:
- `[transport-udp]` and `[transport-tcp]`
- `[endpoint_1001]` through `[endpoint_2003]`
- Auth sections for each user

### Check extensions.conf
```powershell
wc -l .\docker-asterisk\conf\extensions.conf
# Should show ~200+ lines
```

Should contain:
- `[from-internal]` context
- IVR extension 5000 handling
- Recording and bridging logic
- FastAPI webhook calls

---

## Step 5: Start Docker Services

### First-time deployment
```powershell
docker-compose up -d --build
```

### Normal start (subsequent times)
```powershell
docker-compose up -d
```

### Monitor startup progress
```powershell
docker-compose logs -f
```

Wait for messages:
```
asterisk-1 | [2024-XX-XX XX:XX:XX] NOTICE[XXXXX]: Successfully registered channel type 'Skinny'
asterisk-1 | [2024-XX-XX XX:XX:XX] NOTICE[XXXXX]: Manager registered action CMgrObject
```

When you see these, press `Ctrl+C` to stop following logs.

---

## Step 6: Verify Services Running

### Check containers
```powershell
docker-compose ps
```

Expected:
```
NAME                    STATUS        PORTS
health-seva-asterisk    Up            5060/udp, 5060/tcp, 8088/tcp, 5038/tcp
health-seva-backend     Up            8000/tcp
```

### Test Asterisk
```powershell
docker exec health-seva-asterisk asterisk -rx "core show version"
```

Should output: `Asterisk X.X.X`

### Test FastAPI
```powershell
curl http://localhost:8000/health
```

Should return JSON response (may show error if database not initialized).

### Check SIP endpoints
```powershell
docker exec health-seva-asterisk asterisk -rx "pjsip list endpoints"
```

Should show: `1001`, `2001`, `2002`, `2003`, `9001` with `OK` status.

---

## Step 7: Initialize Database

### Option A: Using FastAPI startup
The database auto-initializes on first request:
```powershell
curl http://localhost:8000/health
```

### Option B: Manual database initialization
```powershell
docker exec health-seva-backend python -c "from database import init_db; init_db()"
```

### Verify database created
```powershell
ls -la .\health_seva.db
```

---

## Step 8: Configure Zoiper (Windows)

### Download Zoiper
1. https://www.zoiper.com/en/voip-softphone/download/form
2. Select **Windows** → **Zoiper Lite**
3. Run installer with default settings

### Find Your Windows IP
```powershell
ipconfig
```
Look for line: `IPv4 Address . . . . . . . . . . : 192.168.X.X`

### Create Account 1 (Villager)
1. Zoiper Settings → Accounts → Add
2. **Account Name**: `Villager Test`
3. **Domain/Server**: `127.0.0.1` (or your Windows IP)
4. **Username**: `1001`
5. **Password**: `1234`
6. **Port**: `5060`
7. **Transport**: `UDP`
8. Click Save

Wait for registration (green checkmark).

### Create Account 2 (ASHA Worker)
Repeat with:
- **Username**: `2001` (or `2002`, `2003`)
- **Account Name**: `ASHA Worker 1`
- All other settings same

---

## Step 9: Test IVR Flow

### In Zoiper (Account 1001)
```
1. Click on account "Villager Test" (should show green/registered)
2. In dial field, type: 5000
3. Click Call (phone icon)
4. Wait for beep sound
5. Press key pad: 1 (for English)
6. Listen for routing/connecting sound
```

### Check Dashboard
```powershell
start http://localhost:3000
```
or manually: `http://localhost:3000`

Should show:
- Call appears in "Active Calls"
- ASHA Worker routing info
- Call status updates

### In Another Zoiper Window (Account 2001)
```
1. Incoming call notification appears
2. Click Answer
3. Now connected to Villager
```

---

## Step 10: Verify Recording

After call ends:

### Check recordings directory
```powershell
ls .\recordings\
```

Should show: `call_XXXXXXXXXXXX.wav`

### Check FastAPI logs for recording path
```powershell
docker logs health-seva-backend | findstr "recording"
```

### Test download
```powershell
curl http://localhost:8000/recordings/call_XXXXXXXXXXXX.wav -o test_recording.wav
```

Play recording:
```powershell
powershell -Command (New-Object Media.SoundPlayer 'test_recording.wav').PlaySync()
```

---

## Step 11: Production Hardening (Optional)

### Change Default Passwords
Edit `docker-asterisk/conf/pjsip.conf`:
```conf
[auth_1001]
password=MySecurePassword123
...
```

Restart: `docker-compose restart asterisk`

### Enable Firewall Rules
```powershell
# Allow only SIP
netsh advfirewall firewall add rule name="SIP-UDP" dir=in action=allow protocol=udp localport=5060 remoteip=192.168.1.0/24

# Allow FastAPI from LAN
netsh advfirewall firewall add rule name="FastAPI" dir=in action=allow protocol=tcp localport=8000 remoteip=192.168.1.0/24
```

### Set up monitoring
```powershell
# Continuous health check
while($true) {
    $health = curl -s http://localhost:8000/health | ConvertFrom-Json
    if($health.provider -eq "asterisk") {
        Write-Host "✓ Asterisk OK" -ForegroundColor Green
    } else {
        Write-Host "✗ Asterisk DOWN" -ForegroundColor Red
    }
    Start-Sleep 30
}
```

---

## Step 12: Common Issues & Solutions

### Issue: `docker-compose: command not found`
**Solution**: Install Docker Desktop correctly, restart PowerShell.

### Issue: Port 5060 already in use
**Solution**:
```powershell
# Find what's using port 5060
netstat -ano | findstr ":5060"
# Kill the process (get PID from output)
taskkill /PID <PID> /F
```

### Issue: Asterisk container keeps restarting
**Solution**:
```powershell
docker logs health-seva-asterisk --tail 50
# Check for config errors in pjsip.conf or extensions.conf
```

### Issue: Zoiper won't register
**Solution**:
```powershell
# Check if SIP port is accessible
Test-NetConnection -ComputerName 127.0.0.1 -Port 5060 -InformationLevel Detailed

# Verify endpoint exists in Asterisk
docker exec health-seva-asterisk asterisk -rx "pjsip show endpoint 1001"
```

### Issue: FastAPI crashes during request
**Solution**:
```powershell
# Check database integrity
sqlite3 health_seva.db "PRAGMA integrity_check;"

# Rebuild database
rm health_seva.db
docker restart health-seva-backend
```

---

## Step 13: Monitoring & Maintenance

### Daily Health Check
```powershell
# Check all services running
docker-compose ps

# Check recent errors
docker logs health-seva-asterisk --since 1h --grep ERROR
docker logs health-seva-backend --since 1h --grep ERROR
```

### Weekly Tasks
- [ ] Check storage space for recordings
- [ ] Review call logs for errors
- [ ] Test emergency call flow
- [ ] Verify backups exist

### Monthly Tasks
- [ ] Update Docker images
- [ ] Audit SIP users/passwords
- [ ] Check firewall rules
- [ ] Clean up old recordings

---

## Step 14: Backup & Restore

### Backup Everything
```powershell
# Create backup folder
$date = Get-Date -Format "yyyyMMdd_HHmmss"
mkdir "backup_$date"

# Copy critical files
Copy-Item .\health_seva.db "backup_$date\"
Copy-Item .\recordings "backup_$date\" -Recurse
Copy-Item .\docker-asterisk\conf "backup_$date\" -Recurse
```

### Restore from Backup
```powershell
# Stop containers
docker-compose down

# Restore files
Copy-Item "backup_XXXXXXXX\health_seva.db" .\
Copy-Item "backup_XXXXXXXX\recordings\*" .\recordings\ -Recurse -Force

# Restart
docker-compose up -d
```

---

## Step 15: Deployment Complete!

### Final Checklist
- [x] Docker containers running
- [x] Asterisk SIP endpoints registered
- [x] FastAPI backend operational
- [x] Database initialized
- [x] Zoiper clients configured
- [x] Test call successful
- [x] Recordings saved
- [x] Dashboard accessible

### Next Steps
1. **PRODUCTION**: Replace default passwords with strong ones
2. **BACKUP**: Set up automatic database backups
3. **MONITORING**: Implement call metrics/alerting
4. **SCALING**: Add more ASHA workers (extensions 2004+)
5. **TRAINING**: Test with actual ASHA workers

---

## Support

If issues occur:
1. Check logs: `docker-compose logs -f`
2. Review [ASTERISK_SETUP_GUIDE.md](ASTERISK_SETUP_GUIDE.md)
3. Check [QUICK_START.md](QUICK_START.md)
4. Contact: health-seva-team@example.com

---

**Health Seva – Emergency Call Routing System**
**Deployed on Docker Asterisk PBX**
**Last Updated: 2024**
