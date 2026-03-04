# 🔧 Quick Fix Applied!

## The Issue
The server was binding to `0.0.0.0:8000` which doesn't work in Windows browsers.

## The Fix
Changed to `127.0.0.1:8000` (localhost) for Windows compatibility.

---

## How to Restart the Server

### Step 1: Stop the Current Server
In the terminal where `python api_server.py` is running:
- Press `Ctrl + C`

### Step 2: Restart the Server
```bash
python api_server.py
```

### Step 3: Open Your Browser
Navigate to: **http://localhost:8000**

---

## Alternative URLs (All work the same)
- ✅ http://localhost:8000
- ✅ http://127.0.0.1:8000

## ❌ Don't Use
- ❌ http://0.0.0.0:8000 (This won't work in browsers!)

---

## What You Should See

When the server starts successfully:
```
============================================================
🌾 Starting Crop Recommendation API Server
============================================================
API Documentation: http://localhost:8000/docs
Frontend: http://localhost:8000
============================================================

INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

Then open your browser to **http://localhost:8000** and you'll see the beautiful web interface!

---

## Troubleshooting

### If port 8000 is already in use:
```bash
# Find what's using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID with the number from above)
taskkill /PID <PID> /F
```

### If you get module errors:
```bash
pip install fastapi uvicorn
```

---

**Status: ✅ FIXED**
**Next: Restart server and use http://localhost:8000**
