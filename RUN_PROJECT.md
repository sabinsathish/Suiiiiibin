# 🚀 How to Run Health Seva Project

Complete step-by-step guide to get the system running and see it working.

---

## ✅ Prerequisites (5 minutes)

### 1️⃣ Install Docker Desktop
- **Download**: https://www.docker.com/products/docker-desktop
- **Install**: Follow the installer (restart required)
- **Verify**: Open PowerShell and run:
  ```powershell
  docker --version
  docker-compose --version
  ```
  You should see version numbers (e.g., Docker version 25.0.1)

### 2️⃣ Verify Docker is Running
Look for the **Docker whale icon** in your Windows system tray (bottom-right corner):
- ✅ If visible and icon is steady → Docker is running
- ❌ If not visible → Click Start button to launch Docker Desktop
- Wait 30 seconds for it to fully start

---

## 🎯 Step 1: Start the Project (2 minutes)

### Open PowerShell Terminal
```powershell
# Navigate to the backend folder
cd "c:\Users\Sabin sathi\Downloads\demooo\backend"

# Start all services
docker-compose up -d
```

**Output you'll see:**
```
Creating health-seva-asterisk ...
Creating health-seva-backend ...
Creating health-seva-asterisk ... done
Creating health-seva-backend ... done
```

---

## ✅ Step 2: Verify Everything is Running (1 minute)

### Check Containers
```powershell
docker-compose ps
```

**Expected output** (both containers RUNNING):
```
NAME                 COMMAND                  SERVICE     STATUS      PORTS
health-seva-asterisk "entrypoint.sh"         asterisk    Up 2 minutes  5038/tcp, 5060/tcp, 5060/udp, 8088/tcp, 10000-10100/udp
health-seva-backend  "python main.py"        backend     Up 2 minutes  0.0.0.0:8000->8000/tcp
```

### Check FastAPI Health
```powershell
curl http://localhost:8000/health
```

**Expected output:**
```json
{"status": "healthy", "database": "ok"}
```

### Check Asterisk is Ready
```powershell
docker logs health-seva-asterisk | tail -10
```

**Expected output** (contains):
```
[bootstrap] Asterisk PBX ready
[res_pjsip] PJSIP module loaded
```

✅ **All three checks pass? System is running!**

---

## 🎮 Step 3: Set Up SIP Clients (Zoiper) - 5 minutes

### Download Zoiper
1. Go to: https://www.zoiper.com/en/voip-softphone/download/form
2. Select **Windows**
3. Click **Download** → Follow installer → **Launch Zoiper**

### Create SIP Account #1 (Caller - 1001)
In Zoiper:
1. Click **Settings** (gear icon)
2. Click **Accounts** → **+ Add Account**
3. Enter these details:
   ```
   Display Name:     Ramesh (caller)
   Extension/User:   1001
   Password:         1234
   Domain:           127.0.0.1
   Port:             5060
   Protocol:         SIP (UDP)
   ```
4. Click **Save**
5. **Wait 5-10 seconds** → Look for green checkmark ✅ (means registered)

### Create SIP Account #2 (ASHA Worker - 2001)
Repeat the same, but:
```
Display Name:     Lakshmi (ASHA Worker)
Extension/User:   2001
Password:         1234
Domain:           127.0.0.1
Port:             5060
```

✅ Both accounts should show green checkmark

**🔍 Tip**: If not registering (red ❌), check:
- Docker is running: `docker-compose ps`
- Firewall allows UDP 5060: Windows Defender → Firewall → Allow app through

---

## 📞 Step 4: Make Your First Call (3 minutes)

### Scenario Setup
- **Caller**: Ramesh (Account 1001) calls emergency hotline
- **Receiver**: ASHA Worker Lakshmi (Account 2001) answers
- **System**: Records conversation

### Execute Call Flow

#### On Caller's Zoiper (1001):
1. Select **Account 1001 (Ramesh)** from dropdown (top-left)
2. Type in dial box: **5000**
3. Click **Call** button or press Enter
4. You'll hear: **Beep beep** (Asterisk answering)

#### IVR Prompt Plays:
- System says: *"Select language: press 1 for English, 2 for Kannada, 3 for Hindi"*

#### Press 1 (English)
- You'll hear a short pause while system routes the call
- System automatically connects you to Lakshmi (extension 2001)

#### On Receiver's Zoiper (2001):
- Lakshmi's phone rings
- Click **Accept** to answer

#### Call is Now Connected!
- **Caller (1001)** ↔ **IVR** ↔ **ASHA Worker (2001)**
- Conversation is being **recorded automatically**
- Dashboard is **updating in real-time**

#### End the Call
- Either party clicks **Hang Up**
- Call is saved to database
- Recording is stored in `./recordings/`

---

## 📊 Step 5: View the Dashboard (2 minutes)

### Open Dashboard
Open your web browser and go to:
```
http://localhost:3000
```

### What You'll See

#### Active Calls Section
- Shows any ongoing calls
- Displays: Caller ID, ASHA Worker, Language, Start Time

#### Call Logs Section
- Lists all completed calls
- Details: Caller, Worker, Duration, Language, Status

#### Call Recording
- Click **Download** to listen to the recorded conversation
- File format: WAV (audio only, both participants mixed)
- Location: `c:\Users\Sabin sathi\Downloads\demooo\backend\recordings\`

#### System Status
- Shows health of Asterisk and FastAPI
- Active connections, database status

---

## 🔍 Step 6: Monitor Logs in Real-Time

### Watch Asterisk Activity
```powershell
docker logs -f health-seva-asterisk
```

**You'll see**:
```
[res_pjsip] Channel PJSIP/2001 registered
[app_dial] Dialing PJSIP/2001
[app_mixmonitor] Recording started
```

Press `Ctrl+C` to stop watching logs.

### Watch FastAPI Activity
```powershell
docker logs -f health-seva-backend
```

**You'll see**:
```
INFO: POST /asterisk/route - Processing route request
INFO: Caller 1001, Language: 1 (English)
INFO: Routed to ASHA Worker 2001
INFO: POST /asterisk/recording-callback - Saving recording
```

Press `Ctrl+C` to stop watching logs.

---

## 🧪 Step 7: Test Multiple Scenarios

### Scenario 1: Different Languages
**Caller dials 5000 → Press 2 (Kannada)**
- System routing logic works same way
- Call is recorded with language preference logged

### Scenario 2: Multiple Concurrent Calls
**Open two Zoiper clients** on different user accounts:
- Account 1001 calls 5000
- Account 1002 calls 5000 (create this account first)
- Both calls process simultaneously
- Dashboard shows both active

### Scenario 3: ASHA Worker Fallback
If all ASHA workers (2001-2003) are busy:
- System routes to fallback: Admin (9001)
- Call still connects and records

---

## ❌ Troubleshooting

### Problem: Containers won't start
```powershell
# Stop everything
docker-compose down

# Clean up
docker system prune -f

# Try again
docker-compose up -d
```

### Problem: Zoiper shows red ❌ (not registered)
```powershell
# Check if Asterisk is running
docker-compose ps

# If not running, start it
docker-compose up -d

# Check Asterisk logs
docker logs health-seva-asterisk | grep "pjsip"

# Restart Asterisk
docker-compose restart asterisk
```

### Problem: Can't hear beep when calling 5000
```powershell
# Check FastAPI is responding
curl http://localhost:8000/health

# Check logs
docker logs health-seva-backend
docker logs health-seva-asterisk
```

### Problem: Call won't connect to ASHA worker
```powershell
# Verify ASHA worker account is registered
docker exec health-seva-asterisk asterisk -rx "pjsip list endpoints"

# Check routing logs
docker logs health-seva-backend | grep "route"
```

### Problem: Recording not saved
```powershell
# Check recordings folder
ls c:\Users\Sabin sathi\Downloads\demooo\backend\recordings\

# Check FastAPI logs
docker logs health-seva-backend | grep "recording"
```

---

## 📋 Useful Commands Reference

| Task | Command |
|------|---------|
| **Start System** | `docker-compose up -d` |
| **Stop System** | `docker-compose down` |
| **Check Status** | `docker-compose ps` |
| **View Logs** | `docker logs -f health-seva-asterisk` |
| **Test API** | `curl http://localhost:8000/health` |
| **List SIP Users** | `docker exec health-seva-asterisk asterisk -rx "pjsip list endpoints"` |
| **Enter Asterisk CLI** | `docker exec -it health-seva-asterisk asterisk -r` |
| **Restart Asterisk** | `docker-compose restart asterisk` |
| **View Recordings** | `ls ./recordings/` |
| **Clean Everything** | `docker-compose down && docker system prune -f` |

---

## 📁 File Locations

| Item | Location |
|------|----------|
| **Project Root** | `c:\Users\Sabin sathi\Downloads\demooo\` |
| **Backend** | `c:\Users\Sabin sathi\Downloads\demooo\backend\` |
| **Recordings** | `c:\Users\Sabin sathi\Downloads\demooo\backend\recordings\` |
| **Database** | `c:\Users\Sabin sathi\Downloads\demooo\backend\health_seva.db` |
| **SIP Config** | `c:\Users\Sabin sathi\Downloads\demooo\backend\docker-asterisk\conf\pjsip.conf` |
| **IVR Dialplan** | `c:\Users\Sabin sathi\Downloads\demooo\backend\docker-asterisk\conf\extensions.conf` |

---

## 🎯 Quick Checklist

- [ ] Docker Desktop installed and running
- [ ] Project started: `docker-compose up -d`
- [ ] Containers verified: `docker-compose ps` (both running)
- [ ] FastAPI healthy: `curl http://localhost:8000/health`
- [ ] Zoiper installed
- [ ] Account 1001 created and registered (green ✅)
- [ ] Account 2001 created and registered (green ✅)
- [ ] First call made: 1001 → 5000 → 2001
- [ ] Call connected successfully
- [ ] Dashboard opened: http://localhost:3000
- [ ] Recording found in `./recordings/`

---

## 🎉 Success!

If you've completed all steps above, the system is **fully working**!

**You've successfully:**
- ✅ Started Docker-based Asterisk PBX
- ✅ Configured SIP endpoints
- ✅ Made an IVR call
- ✅ Routed to ASHA worker
- ✅ Recorded conversation
- ✅ Viewed dashboard
- ✅ Verified system health

---

## 📚 Next Steps

### Learn More
- Read [ASTERISK_SETUP_GUIDE.md](./ASTERISK_SETUP_GUIDE.md) for advanced topics
- Read [TECHNICAL_IMPLEMENTATION.md](./TECHNICAL_IMPLEMENTATION.md) for architecture details
- Read [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) for production setup

### Customize
- Change SIP passwords in `pjsip.conf`
- Add more ASHA workers in `pjsip.conf`
- Modify IVR prompts in `extensions.conf`

### Production
- Follow [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md)
- Change default passwords
- Configure Windows Firewall
- Set up backups

---

## 💡 Pro Tips

**Tip 1: Keep terminal open**
```powershell
# Terminal 1: Watch Asterisk logs
docker logs -f health-seva-asterisk

# Terminal 2: Watch Backend logs
docker logs -f health-seva-backend

# Terminal 3: Make calls from here
cd backend
```

**Tip 2: Test ASHA routines**
- Make 3 calls in sequence
- Watch dashboard update in real-time
- Verify recordings for each call

**Tip 3: Debug with Asterisk CLI**
```powershell
docker exec -it health-seva-asterisk asterisk -r
> pjsip list endpoints     # See all SIP accounts
> core show channels       # See active calls
> exit                     # Quit CLI
```

**Tip 4: Export recordings for backup**
```powershell
# Copy all recordings
xcopy ".\recordings\" "D:\Backup\recordings\" /E

# List all recordings
Get-ChildItem .\recordings\ | Select-Object FullName, Length, LastWriteTime
```

---

## 🆘 Still Having Issues?

1. **Check [ASTERISK_SETUP_GUIDE.md](./ASTERISK_SETUP_GUIDE.md)** → Troubleshooting section
2. **Check [TECHNICAL_IMPLEMENTATION.md](./TECHNICAL_IMPLEMENTATION.md)** → Debugging section
3. **Review logs**: `docker logs health-seva-asterisk` and `docker logs health-seva-backend`
4. **Restart everything**: `docker-compose down && docker-compose up -d`

---

**Ready to run? Start with Step 1: Start the Project** ⬆️

**All working? Celebrate! 🎉 You have a fully functional IVR system!**
