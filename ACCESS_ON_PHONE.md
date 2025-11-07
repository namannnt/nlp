# 📱 Access SimplifyRead on Your Phone - Step by Step

## ✅ Your System is Running!

**Backend API**: http://localhost:5000 ✅  
**Mobile App**: http://localhost:8081 ✅  
**Your Computer IP**: 192.168.1.9

---

## 📲 Method 1: Using Expo Go (Easiest - Recommended)

### Step 1: Install Expo Go App
1. Open **Google Play Store** (Android) or **App Store** (iOS)
2. Search for **"Expo Go"**
3. Install the app
4. Open Expo Go

### Step 2: Connect to Your App

**Option A: Scan QR Code**
1. Look at your computer terminal where Expo is running
2. You'll see a **QR code** displayed
3. Open **Expo Go** app on your phone
4. Tap **"Scan QR Code"**
5. Point camera at the QR code on your computer screen
6. Wait for app to load (30 seconds - 1 minute)

**Option B: Enter URL Manually**
1. Make sure your phone is on the **same WiFi** as your computer
2. Open **Expo Go** app
3. Tap **"Enter URL manually"**
4. Type: `exp://192.168.1.9:8081`
5. Tap **"Connect"**
6. Wait for app to load

### Step 3: Use the App!
1. You'll see the SimplifyRead home screen
2. Enter text to simplify
3. Select CEFR level (A1, A2, B1, B2, C1, C2)
4. Tap **"Simplify"**
5. See simplified text with audio!

---

## 🌐 Method 2: Using Web Browser (Alternative)

### On Your Phone's Browser
1. Make sure phone is on **same WiFi** as computer
2. Open **Chrome** or **Safari**
3. Go to: `http://192.168.1.9:8081`
4. The app will load in browser

---

## 🔧 Troubleshooting

### Issue: "Unable to connect"
**Solutions:**
1. Make sure phone and computer are on **same WiFi network**
2. Check if firewall is blocking connection
3. Try restarting Expo: 
   - Press `Ctrl+C` in terminal
   - Run `npx expo start` again
4. Get new QR code and scan again

### Issue: "Network error"
**Solutions:**
1. Check WiFi connection on phone
2. Make sure backend API is running (http://localhost:5000)
3. Restart both servers

### Issue: QR code not showing
**Solutions:**
1. Look in the terminal where you ran `npx expo start`
2. Scroll up to find the QR code
3. Or use manual URL method: `exp://192.168.1.9:8081`

### Issue: App loads but can't simplify text
**Solutions:**
1. Check backend is running: Open browser on computer → http://localhost:5000/health
2. Should see: `{"status": "healthy"}`
3. If not, restart backend: `python backend/api_server.py`

---

## 📍 Current Status

### ✅ What's Running:
- **Backend API**: Port 5000 (AI processing, simplification, grammar)
- **Mobile App**: Port 8081 (React Native/Expo)
- **AI Processing**: Groq API (Llama 3.3 70B)
- **CNN Grammar**: 65M parameters ConvS2S model

### 🔗 Access URLs:
- **Expo Go**: Scan QR code or use `exp://192.168.1.9:8081`
- **Web Browser**: `http://192.168.1.9:8081`
- **API Health**: `http://192.168.1.9:5000/health`

---

## 🎯 Quick Test

### Test Backend API (On Computer):
```bash
# Open browser and go to:
http://localhost:5000/health

# Should see:
{"status": "healthy", "message": "SimplifyRead API is running"}
```

### Test Mobile App:
1. Open Expo Go
2. Scan QR code
3. Enter text: "The magnificent edifice demonstrated extraordinary prowess"
4. Select level: B1
5. Tap Simplify
6. Should see: "The great building showed amazing skill"

---

## 📱 Screenshots Guide

### 1. Expo Go Home Screen
- Look for "Scan QR Code" button
- Or "Enter URL manually" option

### 2. SimplifyRead App
- Text input area at top
- CEFR level selector (A1-C2)
- "Simplify" button
- Results area with simplified text
- Audio play button

### 3. Features to Test
- ✅ Text simplification
- ✅ Different CEFR levels
- ✅ Grammar correction
- ✅ Audio playback (TTS)
- ✅ Copy simplified text

---

## 🚀 Next Steps

### For Development:
- Keep both servers running
- Make changes to code
- App auto-reloads on save
- Test on phone immediately

### For Production:
- Deploy backend to Render/Railway
- Update API URL in code
- Build APK with `eas build`
- Share APK with users

---

## 💡 Pro Tips

1. **Keep Terminal Open**: Don't close the terminal windows where servers are running
2. **Same WiFi**: Phone and computer must be on same network
3. **Firewall**: May need to allow Node.js and Python through firewall
4. **Reload**: Shake phone to open Expo menu and reload if needed
5. **Logs**: Check terminal for errors if something doesn't work

---

## 📞 Need Help?

### Check Logs:
- **Backend logs**: Terminal where `python api_server.py` is running
- **Mobile logs**: Terminal where `npx expo start` is running
- **Phone logs**: Shake phone → "Debug Remote JS"

### Common Commands:
```bash
# Restart backend
cd backend
python api_server.py

# Restart mobile app
npx expo start

# Clear cache
npx expo start --clear

# Get IP address
ipconfig
```

---

## ✅ You're All Set!

Your SimplifyRead app is running and ready to use on your phone!

**Quick Access:**
1. Open Expo Go app
2. Scan QR code from terminal
3. Start simplifying text!

Enjoy! 🎉
