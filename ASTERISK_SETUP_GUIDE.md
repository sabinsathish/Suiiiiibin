# Health Seva – Asterisk Docker Setup Guide

## Overview
Docker-based Asterisk PBX system for multilingual emergency call routing on Windows.

- **OS**: Windows 10/11
- **Container Runtime**: Docker Desktop
- **SIP Server**: Asterisk (Docker)
- **FastAPI Backend**: Python (native or Docker)
- **SIP Clients**: Zoiper (Windows/Android)
- **Network**: localhost + LAN (192.168.x.x)

---

## Prerequisites

### Windows System
1. **Docker Desktop**: https://www.docker.com/products/docker-desktop
   - Install and enable WSL 2 backend (recommended for Windows 11)
   - 4GB RAM minimum for containers

2. **PowerShell 5.0+**: (usually pre-installed)

3. **Python 3.9+**: (if running FastAPI natively)
   - Download from https://www.python.org/

4. **Git Bash** (optional): For Linux-like commands on Windows

---

## Quick Start (5 minutes)

### Step 1: Check Docker Installation
```powershell
docker --version
docker run hello-world
```

### Step 2: Navigate to Project
```powershell
cd c:\Users\<YourUsername>\Downloads\demooo\backend
```

### Step 3: Start Services
```powershell
docker-compose up -d
```

Check status:
```powershell
docker-compose ps
```

Expected output:
```
health-seva-asterisk   running on port 5060 (SIP)
health-seva-backend    running on port 8000 (FastAPI)
```

### Step 4: Verify Asterisk is Running
```powershell
docker exec health-seva-asterisk asterisk -rx "core show version"
```

Should show: `Asterisk X.X.X`

### Step 5: Verify FastAPI Backend
```powershell
curl http://localhost:8000/health
```

Should return:
```json
{
  "status": "ok",
  "service": "Health Seva – ASHA Emergency Call Routing",
  "provider": "asterisk",
  "ivr_extension": "5000"
}
```

---

## Installation & Configuration

### Full Setup from Scratch

#### 1. Stop and Remove Existing Containers
```powershell
docker-compose down
docker system prune -f
```

#### 2. Verify Configuration Files Exist
Check that these files are present in `./docker-asterisk/conf/`:
- `pjsip.conf` ✓ (SIP endpoints)
- `extensions.conf` ✓ (IVR dialplan)

#### 3. Create Recording Directories
```powershell
mkdir -p docker-asterisk\logs
mkdir -p docker-asterisk\audio
mkdir -p docker-asterisk\monitor
mkdir -p recordings
```

#### 4. Update docker-compose.yml (if needed)
On Windows, ensure `network_mode: bridge` and `ASTERISK_HOST` is correctly set.

#### 5. Start Fresh
```powershell
docker-compose up -d --build
```

#### 6. Check Logs
```powershell
docker logs health-seva-asterisk -f
docker logs health-seva-backend -f
```

---

## SIP Users Configuration

All users are configured in `docker-asterisk/conf/pjsip.conf`

| Extension | Name | Role | Password | Notes |
|-----------|------|------|----------|-------|
| **1001** | Villager | Caller | 1234 | Calls 5000 (IVR) |
| **2001** | ASHA Worker 1 | ASHA | 1234 | Receives routed calls |
| **2002** | ASHA Worker 2 | ASHA | 1234 | Receives routed calls |
| **2003** | ASHA Worker 3 | ASHA | 1234 | Receives routed calls |
| **9001** | Admin | Admin | 1234 | Fallback/monitoring |
| **5000** | Health Seva IVR | IVR | - | Emergency hotline |

**To add more ASHA workers:**

Edit `pjsip.conf`:
```conf
[2004]
type=aor
max_contacts=1

[auth_2004]
type=auth
auth_type=userpass
username=2004
password=1234

[endpoint_2004]
type=endpoint
context=from-internal
auth=auth_2004
aors=2004
...
```

Then reload Asterisk:
```powershell
docker exec health-seva-asterisk asterisk -rx "reload"
```

---

## IVR Call Flow

```
Caller dials 5000
        ↓
Asterisk answers
        ↓
IVR plays "Select language" + beep
        ↓
Caller presses:
  1 = English
  2 = Kannada
  3 = Hindi
        ↓
FastAPI matching logic:
  - Identify caller village
  - Find nearest ASHA worker
  - Return SIP extension (2001-2003)
        ↓
Call recorded (MixMonitor)
        ↓
Bridge to ASHA worker
        ↓
Recording saved + dashboard update
        ↓
Call ends
```

---

## Zoiper Setup (Windows)

### Download & Install
1. https://www.zoiper.com/en/voip-softphone/download/form
2. Choose **Windows** → **Zoiper Lite** (free) or **Pro** (paid)
3. Run installer, follow prompts

### Configure SIP Account

#### Get Your Windows Host IP
```powershell
ipconfig
```
Look for "IPv4 Address": e.g., `192.168.1.100`

#### In Zoiper
1. **Settings** → **Accounts** → **Add**
2. Fill in:
   - **Account Name**: "ASHA Worker 1" (or "Villager Test")
   - **Domain**: `192.168.1.100` (your Windows IP)
   - **Username**: `2001` (or `1001` for villager)
   - **Password**: `1234`
   - **Port**: `5060`
   - **Transport**: `UDP`

3. **Advanced**:
   - **Proxy**: `192.168.1.100`
   - **Port**: `5060`

4. Click **Save** → Wait for registration (2-3 seconds)

#### Check Registration Status
- Green icon next to account name = **Registered ✓**
- Red icon = Registration failed (check IP, port, password)

### Test Call (Villager → IVR)
1. In Zoiper, register as **1001** (Villager)
2. Dial: `5000`
3. Listen for IVR prompt
4. Press `1` for English
5. System selects ASHA worker → calls routed
6. Dashboard shows live call

### Test Call (IVR → ASHA Worker)
1. Register **2001** (ASHA Worker 1) in another window/device
2. In main Zoiper (1001), dial `5000`
3. Accept language prompt
4. **2001** should receive incoming call
5. Accept call to bridge

---

## Zoiper Setup (Android)

### Download
- **Google Play Store**: Search "Zoiper"
- Install **Zoiper 5**

### Configure SIP Account
1. Open Zoiper → **Accounts**
2. Tap **+** (Add Account)
3. Choose **Standard SIP**
4. Fill in:
   - **SIP Address**: `2001@192.168.1.100` (use your Windows IP)
   - **Password**: `1234`
   - **Domain**: `192.168.1.100`
   - **Outbound Proxy**: `192.168.1.100:5060`

5. Tap **Register**
6. Wait for **Online** status (green)

### Make a Test Call
- Dial: `5000` from Android device
- Confirm language selection
- Should route to ASHA worker

---

## Docker Commands

### View Running Containers
```powershell
docker-compose ps
```

### View Logs
```powershell
# All services
docker-compose logs -f

# Just Asterisk
docker logs health-seva-asterisk -f

# Just FastAPI
docker logs health-seva-backend -f
```

### Connect to Asterisk CLI
```powershell
docker exec -it health-seva-asterisk asterisk -r
```

Inside Asterisk CLI, useful commands:
```
core show version
pjsip list endpoints
pjsip list channels
core show calls
```

Exit CLI: `exit` or `Ctrl+D`

### Restart a Service
```powershell
docker-compose restart asterisk
docker-compose restart fastapi
```

### Stop All Services
```powershell
docker-compose down
```

### Remove Everything (including data)
```powershell
docker-compose down -v
docker system prune -a
```

---

## Troubleshooting

### Issue: Containers won't start
**Solution:**
```powershell
docker-compose down
docker system prune -f
docker-compose up -d --build
```

### Issue: Zoiper can't register
**Check:**
1. What is your Windows IP? `ipconfig`
2. Is Docker bridge network accessible? `docker network ls`
3. Is Asterisk running? `docker ps`
4. Check Asterisk logs:
   ```powershell
   docker logs health-seva-asterisk | findstr "pjsip\|endpoint"
   ```

### Issue: Call won't route to ASHA worker
**Check:**
1. Are both users registered? (check Asterisk CLI: `pjsip list endpoints`)
2. Is FastAPI backend running? `curl http://localhost:8000/health`
3. Check FastAPI logs: `docker logs health-seva-backend -f`
4. Check dialplan:
   ```powershell
   docker exec health-seva-asterisk asterisk -rx "dialplan show from-internal"
   ```

### Issue: Recordings not being saved
**Check:**
1. Recording directory exists:
   ```powershell
   ls ./recordings
   ```
2. Asterisk has write permissions:
   ```powershell
   docker exec health-seva-asterisk ls -la /var/spool/asterisk/monitor
   ```

### Issue: FastAPI backend crashes
**Solution:**
```powershell
# Check Python dependencies
docker exec health-seva-backend pip list

# Reinstall if needed
docker-compose down
docker-compose up -d --build

# View full error
docker logs health-seva-backend --tail 50
```

---

## Dashboard Access

Once running, open in browser:

```
http://localhost:8000
```

or if running FastAPI natively:
```
http://localhost:3000  (frontend)
http://localhost:8000  (backend API)
```

### Live Features
- **Incoming calls**: Real-time updates
- **Active calls**: See who's talking to whom
- **Call logs**: Historical records
- **Recordings**: Download WAV files
- **Analytics**: Call stats by ASHA worker

---

## Network Configuration (LAN Access)

To allow external devices (Android, other PCs) to reach Asterisk:

### 1. Find Your Windows IP
```powershell
ipconfig
```
Example: `192.168.1.100`

### 2. Open Windows Firewall
```powershell
# Port 5060 (SIP)
netsh advfirewall firewall add rule name="Asterisk SIP" dir=in action=allow protocol=udp localport=5060

# Port 8000 (FastAPI)
netsh advfirewall firewall add rule name="FastAPI" dir=in action=allow protocol=tcp localport=8000

# Port 10000-10100 (RTP)
netsh advfirewall firewall add rule name="Asterisk RTP" dir=in action=allow protocol=udp localport=10000-10100
```

### 3. Configure Devices
- Use Windows IP in Zoiper: `192.168.1.100`
- Both devices on same LAN (WiFi/Ethernet)

### 4. Test External Access
```bash
# From another computer on LAN
curl http://192.168.1.100:8000/health
```

---

## Production Deployment

### Recommended Changes
1. **Use strong passwords** (not `1234`)
2. **Enable SRTP** (encrypted SIP)
3. **Configure firewall rules** (only allow LAN)
4. **Set up HTTPS** for FastAPI (use nginx reverse proxy)
5. **Enable AMI authentication** (separate credentials)
6. **Configure backup recordings** (external storage)

### Hardening Checklist
- [ ] Change all default SIP passwords
- [ ] Limit SIP ports to LAN only
- [ ] Enable call recording encryption
- [ ] Set up log rotation (Asterisk logs)
- [ ] Configure backup/restore procedure
- [ ] Test failover scenario
- [ ] Set up monitoring/alerting

---

## Support & Debugging

### Enable Verbose Logging
```powershell
# In Asterisk CLI
docker exec -it health-seva-asterisk asterisk -r
(inside CLI)
> set debug on
> set verbose 3
```

### Capture SIP Traffic
```powershell
# Using tcpdump (if available in Docker image)
docker exec health-seva-asterisk tcpdump -i any -n port 5060
```

### Check Database
```powershell
# SQLite database location
ls ./health_seva.db

# Query active calls
sqlite3 health_seva.db "SELECT * FROM active_calls;"
```

---

## Additional Resources

- **Asterisk Docs**: https://wiki.asterisk.org/
- **PJSIP Module**: https://wiki.asterisk.org/wiki/display/AST/Asterisk+16+PJSIP+Introduction
- **Zoiper Support**: https://www.zoiper.com/en/support
- **Docker Docs**: https://docs.docker.com/

---

## Next Steps

1. ✓ Docker environment running
2. ✓ Asterisk + FastAPI started
3. → Install Zoiper on 2+ devices
4. → Test IVR call flow
5. → Monitor recordings & analytics
6. → Deploy to production

---

**Health Seva Team** | Emergency Call Routing System
