# Health Seva – QUICK START (Windows)

## One-Time Setup (5 minutes)

### 1. Install Docker Desktop
- Download: https://www.docker.com/products/docker-desktop
- Install with default settings
- Restart Windows when prompted

### 2. Verify Docker Works
Open PowerShell (Administrator):
```powershell
docker --version
docker run hello-world
```

### 3. Clone/Download Project
```powershell
cd c:\Users\<YourUsername>\Downloads\demooo\backend
```

### 4. Start Everything
```powershell
docker-compose up -d
```

Wait 10-15 seconds for containers to boot.

### 5. Verify Services Running
```powershell
docker-compose ps
```

All containers should show `Up`. If not, check logs:
```powershell
docker logs health-seva-asterisk -f
```

---

## Test the System (2 minutes)

### Terminal 1: Check Backend
```powershell
curl http://localhost:8000/health
```

Should return JSON with `"provider": "asterisk"`.

### Terminal 2: Open Dashboard
```powershell
start http://localhost:3000
```
or manually open browser: **http://localhost:3000**

### Terminal 3: Check SIP Users
```powershell
curl http://localhost:8000/asterisk/sip-users
```

---

## Install Zoiper (Windows SIP Client)

1. Download: https://www.zoiper.com/en/voip-softphone/download/form
2. Install → Restart Zoiper
3. Create two accounts:

**Account 1 (Villager):**
- Username: `1001`
- Password: `1234`
- Domain: `127.0.0.1` (or your Windows IP if testing from other device)
- Port: `5060`
- Transport: `UDP`

**Account 2 (ASHA Worker):**
- Username: `2001`
- Password: `1234`
- Domain: `127.0.0.1`
- Port: `5060`
- Transport: `UDP`

Both should show **green check** = registered.

---

## Test an Emergency Call

### From Villager (1001)
1. In Zoiper, select Account **1001**
2. Dial: `5000`
3. Listen to IVR beep
4. Press `1` for English

### On ASHA Worker (2001)
1. In another Zoiper instance, select Account **2001**
2. Incoming call appears (from 1001)
3. Click **Answer**
4. Call is now bridged between Villager → ASHA

### In Dashboard
- Refresh http://localhost:3000
- See live call in "Active Calls"
- Recording shows as WAV file

---

## Stop Services

```powershell
docker-compose down
```

---

## Restart Services

```powershell
docker-compose up -d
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
- Use that IP in Zoiper domain (e.g., `192.168.1.100`)
- Make sure `127.0.0.1` is correct if on same machine

### Can't dial 5000
- Check Asterisk: `docker exec health-seva-asterisk asterisk -rx "core show calls"`
- Check logs: `docker logs health-seva-asterisk -f`

### No audio in call
- Check RTP ports: `docker-compose logs health-seva-asterisk | findstr "RTP"`
- Windows firewall might be blocking → see **ASTERISK_SETUP_GUIDE.md**

---

## For More Details

See **ASTERISK_SETUP_GUIDE.md** in project root.

---

**Ready to test emergency calls!** 📞🏥
