# 📘 Health Seva Documentation Index

**Start here!** This document guides you through all available resources.

---

## 🚀 Quick Links

| Document | Purpose | Time | Audience |
|----------|---------|------|----------|
| **[QUICK_START.md](./QUICK_START.md)** | 5-minute setup | 5 min | Everyone - **START HERE** |
| **[ASTERISK_SETUP_GUIDE.md](./ASTERISK_SETUP_GUIDE.md)** | Complete reference | 30 min | Technical staff |
| **[DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md)** | Production deployment | 60 min | DevOps/System admins |
| **[TECHNICAL_IMPLEMENTATION.md](./TECHNICAL_IMPLEMENTATION.md)** | Architecture details | 45 min | Developers |
| **[IMPLEMENTATION_SUMMARY.md](./IMPLEMENTATION_SUMMARY.md)** | Complete overview | 20 min | Project managers |
| **[README.md](./README.md)** | System overview | 15 min | Everyone |

---

## 🎯 Choose Your Path

### ➡️ Path 1: I Just Want It Working (5 minutes)

```
1. Read: QUICK_START.md
2. Run: docker-compose up -d
3. Install: Zoiper
4. Test: Dial 5000
5. Done! ✅
```

**Go to**: [QUICK_START.md](./QUICK_START.md)

---

### ➡️ Path 2: I Need Full Setup Instructions (30 minutes)

```
1. Read: QUICK_START.md (5 min)
2. Read: ASTERISK_SETUP_GUIDE.md (15 min)
3. Configure: Windows Firewall (5 min)
4. Deploy: docker-compose up -d (5 min)
5. Test: Multiple devices (5 min)
6. Done! ✅
```

**Go to**: [ASTERISK_SETUP_GUIDE.md](./ASTERISK_SETUP_GUIDE.md)

---

### ➡️ Path 3: I'm Deploying to Production (60 minutes)

```
1. Read: IMPLEMENTATION_SUMMARY.md (20 min)
2. Follow: DEPLOYMENT_GUIDE.md checklist (30 min)
3. Security hardening (10 min)
4. Backup/monitoring setup (10 min)
5. Done! ✅
```

**Go to**: [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md)

---

### ➡️ Path 4: I'm a Developer (45 minutes)

```
1. Read: IMPLEMENTATION_SUMMARY.md (10 min)
2. Read: TECHNICAL_IMPLEMENTATION.md (30 min)
3. Review: Code changes (5 min)
4. Customize: As needed (varies)
5. Done! ✅
```

**Go to**: [TECHNICAL_IMPLEMENTATION.md](./TECHNICAL_IMPLEMENTATION.md)

---

## 📁 What Each Document Contains

### QUICK_START.md
**For**: Everyone who wants to get running immediately  
**Contains**:
- One-time setup (5 min)
- Start/stop commands
- Test an emergency call
- Stop instructions
- Basic troubleshooting

### ASTERISK_SETUP_GUIDE.md
**For**: Technical staff setting up the system  
**Contains**:
- Prerequisites (Docker, Python, etc.)
- Installation & configuration
- SIP user management
- IVR call flow explanation
- Zoiper setup (Windows + Android)
- Docker commands
- Troubleshooting guide
- Network configuration
- Production hardening checklist

### DEPLOYMENT_GUIDE.md
**For**: DevOps/System administrators  
**Contains**:
- Pre-deployment checklist
- File structure verification
- Environment variable setup
- Service deployment steps
- Database initialization
- Zoiper configuration
- Test scenarios
- Production hardening
- Monitoring & maintenance
- Backup & restore procedures

### TECHNICAL_IMPLEMENTATION.md
**For**: Developers and architects  
**Contains**:
- Migration overview
- Complete architecture diagrams
- Configuration file details
- FastAPI integration points
- Database schema
- Call flow sequence diagrams
- Windows network configuration
- Testing scenarios
- Performance specifications
- Troubleshooting matrix

### IMPLEMENTATION_SUMMARY.md
**For**: Project managers and team leads  
**Contains**:
- What has been implemented
- File structure (what changed)
- Quick start command
- Verification steps
- First test call walkthrough
- System architecture (single diagram)
- Key changes from old system
- Performance baseline
- Next steps (short/medium/long-term)

### README.md
**For**: Everyone (project overview)  
**Contains**:
- Architecture overview
- Key features
- Quick start (TL;DR)
- SIP extensions
- IVR call flow
- Directory structure
- Docker services
- API endpoints
- Zoiper setup
- Common commands
- Troubleshooting

---

## 🔧 Setup Commands

### One-Line Start
```powershell
cd backend && docker-compose up -d
```

### Verify Running
```powershell
docker-compose ps
curl http://localhost:8000/health
```

### View Logs
```powershell
docker-compose logs -f
```

### Stop Services
```powershell
docker-compose down
```

---

## 🎓 Learning Resources

### Understand the System
1. Start: [README.md](./README.md) – 15 min overview
2. Deep dive: [TECHNICAL_IMPLEMENTATION.md](./TECHNICAL_IMPLEMENTATION.md) – 45 min
3. Hands-on: Follow [QUICK_START.md](./QUICK_START.md) – 5 min

### Set It Up
1. Prerequisites: [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) – Step 1-3
2. Start services: [QUICK_START.md](./QUICK_START.md) – Steps 1-2
3. Configure clients: [ASTERISK_SETUP_GUIDE.md](./ASTERISK_SETUP_GUIDE.md) – Zoiper section

### Troubleshoot Issues
1. Check: [ASTERISK_SETUP_GUIDE.md](./ASTERISK_SETUP_GUIDE.md) → Troubleshooting
2. Diagnose: [TECHNICAL_IMPLEMENTATION.md](./TECHNICAL_IMPLEMENTATION.md) → Troubleshooting Matrix
3. Get help: Follow debug steps in [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md)

---

## 📋 Typical Questions & Answers

**Q: How do I start the system?**  
A: `docker-compose up -d` (See [QUICK_START.md](./QUICK_START.md))

**Q: Why isn't Zoiper registering?**  
A: Check [ASTERISK_SETUP_GUIDE.md](./ASTERISK_SETUP_GUIDE.md) → Troubleshooting

**Q: How do I add more ASHA workers?**  
A: See [IMPLEMENTATION_SUMMARY.md](./IMPLEMENTATION_SUMMARY.md) → Advanced Usage

**Q: What if I want to change the IVR prompts?**  
A: See [IMPLEMENTATION_SUMMARY.md](./IMPLEMENTATION_SUMMARY.md) → Advanced Usage

**Q: How do I access the dashboard?**  
A: Open `http://localhost:3000` or `http://localhost:8000` in browser

**Q: Where are the call recordings stored?**  
A: `./backend/recordings/call_*.wav`

**Q: How do I backup the database?**  
A: See [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) → Backup & Restore

**Q: Can I access from my phone?**  
A: Yes! Get Windows IP via `ipconfig`, use that in Zoiper Android. See [ASTERISK_SETUP_GUIDE.md](./ASTERISK_SETUP_GUIDE.md) → Zoiper Setup (Android)

---

## 🚨 Critical Files

**These files must exist and be correct**:

```
backend/
├── docker-compose.yml          ✓ Main orchestration
├── docker-asterisk/conf/
│   ├── pjsip.conf              ✓ SIP users
│   └── extensions.conf         ✓ IVR dialplan
└── requirements.txt            ✓ Dependencies
```

**Check them**: See [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) → Step 4

---

## 🆘 Getting Help

### Issue Troubleshooting
1. **Containers won't start**: [ASTERISK_SETUP_GUIDE.md](./ASTERISK_SETUP_GUIDE.md#troubleshooting)
2. **Zoiper can't register**: [ASTERISK_SETUP_GUIDE.md](./ASTERISK_SETUP_GUIDE.md#zoiper-configuration-windows)
3. **Call won't route**: [TECHNICAL_IMPLEMENTATION.md](./TECHNICAL_IMPLEMENTATION.md#troubleshooting-matrix)
4. **No recordings**: [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md#step-10-verify-recording)

### View Logs
```powershell
# All services
docker-compose logs -f

# Just Asterisk
docker logs health-seva-asterisk -f

# Just FastAPI
docker logs health-seva-backend -f
```

### Check System Health
```powershell
docker-compose ps
docker exec health-seva-asterisk asterisk -rx "core show status"
curl http://localhost:8000/asterisk/health
```

---

## ✅ Verification Checklist

After setup, verify everything works:

- [ ] Docker running: `docker ps`
- [ ] Asterisk healthy: `docker logs health-seva-asterisk | tail -5`
- [ ] FastAPI responding: `curl http://localhost:8000/health`
- [ ] SIP endpoints: `docker exec health-seva-asterisk asterisk -rx "pjsip list endpoints"`
- [ ] Zoiper accounts created and registered (green checkmark)
- [ ] Test call: 1001 → 5000 → confirmed IVR prompt
- [ ] Recording created: `ls ./recordings/`
- [ ] Dashboard loads: `http://localhost:3000`

**All checked?** → You're ready to deploy! 🚀

---

## 📚 Document Map

```
Health Seva Documentation
│
├─ START HERE
│  └─ QUICK_START.md (5 min) ← First time? Start here!
│
├─ SETUP GUIDES
│  ├─ ASTERISK_SETUP_GUIDE.md (30 min)
│  ├─ DEPLOYMENT_GUIDE.md (60 min)
│  └─ README.md (15 min)
│
├─ DEEP DIVES
│  ├─ TECHNICAL_IMPLEMENTATION.md (45 min)
│  └─ IMPLEMENTATION_SUMMARY.md (20 min)
│
├─ THIS INDEX
│  └─ DOCUMENTATION_INDEX.md (you are here)
│
└─ REFERENCE
   ├─ Code: ./backend/routes/asterisk.py
   ├─ Config: ./backend/docker-asterisk/conf/
   └─ Database: ./backend/health_seva.db
```

---

## 🎯 Typical Timeline

| Phase | Duration | Activity |
|-------|----------|----------|
| **Setup** | 5-10 min | Read QUICK_START, run docker-compose |
| **Verification** | 5 min | Check services running |
| **Client Setup** | 10 min | Download & configure Zoiper |
| **Testing** | 5 min | Make first test call |
| **Troubleshooting** | 10-30 min | Fix any issues (usually quick) |
| **Documentation** | 30 min | Review ASTERISK_SETUP_GUIDE |
| **Deployment** | 60 min | Follow DEPLOYMENT_GUIDE for production |

**Total**: ~2-3 hours from nothing to production-ready

---

## 🏁 Ready to Start?

### **Most Users → [QUICK_START.md](./QUICK_START.md)**

Takes 5 minutes, gets the system running.

### **Need More Detail? → [ASTERISK_SETUP_GUIDE.md](./ASTERISK_SETUP_GUIDE.md)**

Complete reference with all options and configurations.

### **Going to Production? → [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md)**

Production checklist and hardening steps.

### **Developer? → [TECHNICAL_IMPLEMENTATION.md](./TECHNICAL_IMPLEMENTATION.md)**

Architecture deep dive and integration details.

---

## 📞 Contact & Support

- **Asterisk**: https://wiki.asterisk.org/ | https://forums.asterisk.org/
- **Zoiper**: https://www.zoiper.com/en/support
- **Docker**: https://docs.docker.com/ | https://forums.docker.com/
- **FastAPI**: https://fastapi.tiangolo.com/ | GitHub discussions

---

**Welcome to Health Seva!** 🏥💙

**Version**: 2.0 (Docker Asterisk)  
**Last Updated**: 2024  
**Status**: Production Ready ✅  

📖 Pick a guide above and get started!
