# Health Seva – ASHA Emergency Call Routing

**Docker-based Asterisk PBX + Multilingual IVR + ASHA Worker Routing**

Fully functional emergency call center for rural healthcare on **Windows** with Docker.

## Architecture

```
Windows Host
   ↓
Docker Desktop
   ↓
┌─────────────────────────────────────┐
│  Docker Compose                     │
├─────────────────────────────────────┤
│  ├─ Asterisk PBX (SIP: 5060)        │
│  │  ├─ PJSIP endpoints (1001-2003)  │
│  │  ├─ IVR dialplan (5000)          │
│  │  └─ MixMonitor recording         │
│  └─ FastAPI Backend (8000)          │
│     ├─ SQLite database              │
│     ├─ ASHA matching logic          │
│     └─ WebSocket dashboard updates  │
└─────────────────────────────────────┘
   ↓
Zoiper SIP Clients (Windows/Android/Mac)
```

## Key Features

✅ **Docker-only** – No native Asterisk installation  
✅ **Windows-native** – Runs on Windows 10/11 with Docker Desktop  
✅ **Fully offline** – LAN-only, no cloud dependency  
✅ **Multilingual IVR** – English / Kannada / Hindi prompts  
✅ **ASHA Routing** – Intelligent worker matching by village proximity  
✅ **Call Recording** – Automatic WAV format storage  
✅ **Live Dashboard** – Real-time call monitoring + analytics  
✅ **SIP Standard** – Works with any PJSIP-compatible client  

---

## Quick Start (5 minutes)

### Prerequisites
- Windows 10/11
- Docker Desktop (https://www.docker.com/products/docker-desktop)
- Zoiper SIP client (free download)

### Step 1: Start Services
```powershell
cd .\backend
docker-compose up -d
```

### Step 2: Verify Running
```powershell
docker-compose ps
curl http://localhost:8000/health
```

### Step 3: Configure Zoiper
- Download: https://www.zoiper.com/
- Create account with username `1001`, password `1234`, domain `127.0.0.1:5060`
- Create second account with username `2001` (ASHA Worker)

### Step 4: Test IVR Call
```
In Zoiper (1001) → Dial 5000 → Press 1 (English) → Connects to ASHA (2001)
```

### Step 5: Open Dashboard
```
http://localhost:3000  (or :8000 for API)
```

---

## SIP Extensions

| Ext | Name | Role | Password | Notes |
|-----|------|------|----------|-------|
| **1001** | Ramesh | Villager/Caller | 1234 | Dials 5000 (IVR) |
| **2001** | Lakshmi | ASHA Worker | 1234 | Receives routed calls |
| **2002** | Meena | ASHA Worker | 1234 | Receives routed calls |
| **2003** | Kavya | ASHA Worker | 1234 | Receives routed calls |
| **9001** | Emergency Admin | Admin/Fallback | 1234 | Fallback extension |
| **5000** | Health Seva IVR | Emergency Hotline | — | **← Callers dial this** |

---

## IVR Call Flow

```
Caller dials 5000
       ↓
Asterisk answers + plays IVR prompt
       ↓
"Select language: 1=English, 2=Kannada, 3=Hindi"
       ↓
Caller presses 1
       ↓
FastAPI routing engine:
  - Identifies caller by SIP extension
  - Fetches caller's village from database
  - Finds nearest available ASHA worker
  - Returns SIP extension (2001/2002/2003)
       ↓
Call recording starts (MixMonitor)
       ↓
Dial ASHA extension (60-second timeout)
       ↓
If answered → bridge voices
If timeout → playback busy message
       ↓
Recording saved to ./recordings/call_*.wav
       ↓
Dashboard updates (WebSocket)
```

---

## Directory Structure

```
demooo/
├── QUICK_START.md                 ← Start here!
├── ASTERISK_SETUP_GUIDE.md        ← Detailed guide
├── DEPLOYMENT_GUIDE.md            ← Production checklist
├── backend/
│   ├── docker-compose.yml         ← Main orchestration
│   ├── main.py                    ← FastAPI entry point
│   ├── config.py                  ← Environment config
│   ├── requirements.txt           ← Python dependencies
│   ├── database.py                ← SQLite models
│   ├── telephony.py               ← Asterisk integration
│   ├── docker-asterisk/
│   │   ├── conf/
│   │   │   ├── pjsip.conf        ← SIP users + auth
│   │   │   └── extensions.conf   ← IVR dialplan
│   │   ├── logs/                 ← Asterisk logs
│   │   ├── monitor/              ← Call recordings
│   │   └── audio/                ← Custom IVR prompts
│   ├── routes/
│   │   ├── asterisk.py           ← Asterisk webhooks (IVR routing)
│   │   ├── calls.py              ← Call management API
│   │   ├── auth.py               ← JWT authentication
│   │   └── asha.py               ← ASHA worker management
│   ├── services/
│   │   ├── asterisk_service.py   ← ASHA matching logic
│   │   ├── call_service.py       ← Call database ops
│   │   └── recording_service.py  ← Recording storage
│   ├── recordings/               ← WAV files (mounted volume)
│   └── health_seva.db            ← SQLite database
├── frontend/
│   ├── index.html                ← Dashboard
│   ├── css/styles.css            ← Styling
│   └── js/
│       ├── api.js                ← API calls
│       ├── dashboard.js          ← UI logic
│       └── websocket.js          ← Real-time updates
└── README.md                       ← This file
```

---

## Docker Compose Services

### Asterisk Container
```yaml
image: asterisk:latest
ports:
  - "5060:5060/udp"   # SIP
  - "10000-10100:10000-10100/udp"  # RTP media
  - "5038:5038/tcp"   # AMI (Asterisk Management)
  - "8088:8088/tcp"   # ARI (REST API)
volumes:
  - pjsip.conf (SIP endpoints)
  - extensions.conf (dialplan)
  - recordings/ (call storage)
```

### FastAPI Container
```yaml
image: python:3.11-slim
ports:
  - "8000:8000/tcp"
volumes:
  - ./backend (code mount)
environment:
  - DATABASE_URL=sqlite:////app/health_seva.db
  - ASTERISK_HOST=docker.for.win.localhost
  - EMERGENCY_EXTENSION=5000
```

---

## API Endpoints

### Asterisk Integration
```
POST /asterisk/route
  Input: caller, language, uid
  Output: ASHA SIP extension
  Called by: Asterisk dialplan via CURL

POST /asterisk/ivr-start
  Called: When caller dials 5000
  
POST /asterisk/recording-callback
  Called: After call ends + recording saved

GET  /asterisk/sip-users
  Output: List of all SIP extensions + credentials

GET  /asterisk/health
  Output: Asterisk status + IVR config
```

### Call Management
```
GET /call-logs
  Output: Historical call records

GET /active-calls
  Output: Currently ringing/active calls

GET /health
  Output: System status
```

---

## Zoiper Setup (Windows)

### Installation
1. Download: https://www.zoiper.com/en/voip-softphone/download/form
2. Choose **Windows** → **Zoiper Lite** (free)
3. Run installer

### Configure SIP Account

**Account 1 – Villager:**
```
Account Name:  Villager Test
Username:      1001
Password:      1234
Domain:        127.0.0.1
Port:          5060
Transport:     UDP
```

**Account 2 – ASHA Worker:**
```
Account Name:  ASHA Worker 1
Username:      2001
Password:      1234
Domain:        127.0.0.1
Port:          5060
Transport:     UDP
```

Both should show **green checkmark** (registered).

### Test Call
```
1. Select "Villager Test" account
2. Dial: 5000
3. Wait for beep
4. Press: 1 (English)
5. Listen for "Connecting to ASHA worker"
6. Check Zoiper (2001) for incoming call
7. Accept call to bridge
```

---

## Zoiper Setup (Android)

### Installation
- Google Play Store → Search "Zoiper"
- Install **Zoiper 5**

### Configure
1. Open Zoiper → Accounts
2. Tap + → Standard SIP
3. Fill:
   - **SIP Address**: `2001@<WINDOWS_IP>`
   - **Password**: `1234`
   - **Domain**: `<WINDOWS_IP>`
4. Tap Register

Find Windows IP:
```powershell
ipconfig  # Look for "IPv4 Address: 192.168.x.x"
```

---

## Common Commands

### Start Services
```powershell
docker-compose up -d
```

### Stop Services
```powershell
docker-compose down
```

### View Logs
```powershell
docker logs health-seva-asterisk -f
docker logs health-seva-backend -f
```

### Connect to Asterisk CLI
```powershell
docker exec -it health-seva-asterisk asterisk -r
```

Inside Asterisk:
```
> core show version
> pjsip list endpoints
> core show calls
> dialplan show from-internal
```

### Check SIP Registration
```powershell
docker exec health-seva-asterisk asterisk -rx "pjsip list endpoints"
```

### View Recorded Calls
```powershell
ls .\recordings\
```

### Test Backend Health
```powershell
curl http://localhost:8000/health
curl http://localhost:8000/asterisk/sip-users
```

---

## Troubleshooting

### Containers won't start
```powershell
docker-compose down
docker system prune -f
docker-compose up -d
```

### Zoiper won't register (red icon)
- Check Windows IP: `ipconfig`
- Verify Asterisk running: `docker ps`
- Check Asterisk SIP: `docker exec health-seva-asterisk asterisk -rx "pjsip list endpoints"`
- Review logs: `docker logs health-seva-asterisk -f | findstr "pjsip"`

### Call won't route
1. Check FastAPI: `curl http://localhost:8000/health`
2. Check logs: `docker logs health-seva-backend -f`
3. Verify extension exists: `docker exec health-seva-asterisk asterisk -rx "pjsip show endpoint 2001"`

### No audio during call
- Windows Firewall might be blocking RTP (ports 10000-10100)
- See **ASTERISK_SETUP_GUIDE.md** → Network Configuration

---

## Documentation

- **[QUICK_START.md](./QUICK_START.md)** – 5-minute setup guide
- **[ASTERISK_SETUP_GUIDE.md](./ASTERISK_SETUP_GUIDE.md)** – Complete reference
- **[DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md)** – Production checklist

---

## Architecture Decisions

### Why Docker?
- Asterisk is complex to build from source on Windows
- Docker image (asterisk:latest) is pre-compiled, tested, production-ready
- Easy to manage, restart, version control

### Why Asterisk?
- Industry standard PBX
- Excellent PJSIP module (modern SIP implementation)
- Built-in recording (MixMonitor)
- Flexible dialplan for custom routing

### Why PJSIP?
- Modern SIP library (replaces chan_sip)
- Better security + standards compliance
- Works with all major SIP clients (Zoiper, Linphone, etc.)

### Why FastAPI?
- Fast, async, production-ready
- Easy WebSocket support for real-time dashboard
- Clean REST API for routing logic

---

## Performance Specs

| Metric | Limit |
|--------|-------|
| Concurrent Calls | 50+ |
| ASHA Workers | 10+ |
| Villages | Unlimited |
| Recording Storage | 100GB+ |
| Database Size | 1GB+ |
| CPU (Docker) | 1 core |
| Memory (Docker) | 512MB |

---

## Security Notes

⚠️ **Default Configuration**
- SIP password `1234` (change in production)
- No SRTP encryption (enable for production)
- No rate limiting (add for production)
- Localhost-only (restrict firewall for production)

✅ **Production Hardening**
1. Change all SIP passwords
2. Enable SRTP for encrypted audio
3. Configure Windows Firewall (LAN-only)
4. Set up HTTPS reverse proxy (nginx)
5. Enable audit logging
6. Backup database regularly

See [ASTERISK_SETUP_GUIDE.md](./ASTERISK_SETUP_GUIDE.md#production-deployment)

---

## Support & Documentation

- **Asterisk Wiki**: https://wiki.asterisk.org/
- **Zoiper Docs**: https://www.zoiper.com/en/support
- **Docker Docs**: https://docs.docker.com/
- **FastAPI**: https://fastapi.tiangolo.com/

---

## License

Health Seva – Emergency Call Routing System  
Open source | Healthcare MVP | 2024

**Next Steps**: See [QUICK_START.md](./QUICK_START.md) to begin!
sudo cp backend/asterisk/extensions.conf /etc/asterisk/
asterisk -rx "pjsip reload"
asterisk -rx "dialplan reload"
```

### 4. Linphone

**Caller device:**
- Username: `1001` / Password: `1234` / Domain: `YOUR_SERVER_IP`

**ASHA device:**
- Username: `2001` / Password: `1234` / Domain: `YOUR_SERVER_IP`

### 5. Frontend
```powershell
cd frontend
python -m http.server 3000
```
Login: `9980878406` / `admin123`

## IVR Menu (Dial 5000)

| Key | Language | Welcome audio |
|-----|----------|---------------|
| 1 | English | `english_welcome.wav` |
| 2 | Kannada | `kannada_welcome.wav` |
| 3 | Hindi | `hindi_welcome.wav` |

## API Endpoints

| Route | Purpose |
|-------|---------|
| `GET /asterisk/route?caller=1001&lang=2` | ASHA extension for dialplan |
| `POST /asterisk/ivr-start` | IVR answered notification |
| `GET /asterisk/sip-users` | Linphone setup directory |
| `POST /simulate-call` | Dashboard demo |

## Recordings

- Asterisk: `/var/spool/asterisk/monitor/health-seva/`
- Backend copy: `backend/recordings/`
- URL: `http://localhost:8000/recordings/<file>`

## Project Structure

```
backend/
├── asterisk/
│   ├── pjsip.conf
│   ├── extensions.conf      # IVR 5000 dialplan
│   ├── sounds/custom/       # IVR WAV files
│   └── monitor/
├── scripts/generate_ivr_audio.py
├── routes/asterisk.py
└── services/asterisk_service.py
```

## Demo Without Asterisk

Dashboard → **Simulate IVR Call** (pick language + village).

## Troubleshooting

- **No IVR audio**: Run `generate-ivr-audio.ps1`, copy WAV to Asterisk sounds
- **CURL empty**: Ensure FastAPI running on port 8000
- **Linphone fails**: Use server LAN IP, UDP port 5060
