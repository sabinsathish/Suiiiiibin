# Docker Asterisk Setup Guide (Windows)

This document explains how to set up the containerized Asterisk telephony stack using Docker Desktop on Windows.

## 1. Start Asterisk via Docker

1. Ensure **Docker Desktop** is running on your Windows machine.
2. Open a terminal (PowerShell or Command Prompt).
3. Navigate to the `backend` folder:
   ```powershell
   cd "C:\Users\Sabin sathi\Downloads\demooo\backend"
   ```
4. Start the Asterisk container in the background:
   ```powershell
   docker-compose up -d
   ```
5. You can view the logs to ensure it started successfully:
   ```powershell
   docker logs -f health_seva_asterisk
   ```

*Note: The container will map UDP port 5060 for SIP and 10000-10100 for RTP directly to your Windows host. It will also map the `recordings` folder so FastAPI can read the `.wav` files instantly.*

## 2. Zoiper Configuration (Windows Desktop / Android)

We are using Zoiper to simulate the Villager (Caller) and the ASHA Worker (Receiver).

### Find Your IP Address
For the phones (or even the local PC) to reach Docker properly across the network, you must use your Windows machine's physical IPv4 address.
- Open Command Prompt and type `ipconfig`.
- Find your **IPv4 Address** (e.g. `192.168.1.15`).

### A. Windows Desktop (Caller)
1. Download and install Zoiper5 for Windows.
2. Click **Continue as a Free user**.
3. Create a new account using the SIP credentials:
   - **Username / Login:** `1001@192.168.1.15` (Replace with your actual IP)
   - **Password:** `1234`
4. Set **Domain / Outbound proxy**: `192.168.1.15`
5. Zoiper will test protocols. Select **SIP UDP**.
6. Click **Next** to finish.

### B. Android Phones (ASHA Worker)
1. Download Zoiper from the Google Play Store.
2. Connect your phone to the **same Wi-Fi network** as your Windows PC.
3. Tap **Create an account**.
4. Enter the credentials:
   - **Username:** `2001@192.168.1.15` (Replace with your Windows IP)
   - **Password:** `1234`
5. Set Hostname to your Windows IP.
6. Check **SIP UDP**.
7. Tap **Finish**.

## 3. Testing the Call Flow

1. Make sure your FastAPI backend is running (`python main.py` in the `backend` folder).
2. From the **Villager's Zoiper (1001)**, dial **`5000`**.
3. Asterisk will answer the call and play a beep.
4. Press `1`, `2`, or `3` to select your language (e.g., English).
5. Asterisk will use HTTP CURL to ask the FastAPI backend for the matching ASHA worker.
6. The call will ring the **ASHA Worker's Zoiper (2001)**.
7. Upon answering, the live conversation starts, recording begins automatically in `backend/recordings`, and the web dashboard updates locally!
