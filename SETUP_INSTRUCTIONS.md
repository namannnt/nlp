# SimplifyRead - Setup Instructions

This guide will help you connect your React Native app to your Python backend.

## 🐍 Python Backend Setup

### 1. Navigate to Backend Directory
```bash
cd backend
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 3. Start the API Server
```bash
python start_server.py
```

Or manually:
```bash
python api_server.py
```

The server will start at `http://localhost:5000`

### 4. Test the API
Open your browser and go to: `http://localhost:5000/health`

You should see:
```json
{"status": "healthy", "message": "SimplifyRead API is running"}
```

## 📱 React Native App Setup

### 1. Install Dependencies
```bash
npm install
```

### 2. Configure API URL

**For iOS Simulator or Android Emulator:**
- The app is already configured to use `http://localhost:5000`

**For Physical Device Testing:**
1. Find your computer's IP address:
   - Windows: `ipconfig` (look for IPv4 Address)
   - Mac/Linux: `ifconfig` (look for inet address)

2. Update the API URL in both service files:
   ```javascript
   // In services/textSimplifier.js and services/grammarCorrector.js
   const API_BASE_URL = 'http://YOUR_IP_ADDRESS:5000';
   // Example: const API_BASE_URL = 'http://192.168.1.100:5000';
   ```

### 3. Start the React Native App
```bash
npm start
```

Then:
- Press `i` for iOS simulator
- Press `a` for Android emulator
- Scan QR code with Expo Go for physical device

## 🔧 API Endpoints

Your Python backend provides these endpoints:

### Health Check
```
GET /health
```

### Complete Text Processing (Recommended)
```
POST /process-text
Body: {"text": "your complex text here"}
Response: {
  "original_text": "...",
  "simplified_text": "...",
  "final_text": "...",
  "original_score": 45,
  "readability_score": 75,
  "improvement": 30,
  "word_count_original": 150,
  "word_count_final": 120
}
```

### Text Simplification Only
```
POST /simplify
Body: {"text": "your complex text here"}
```

### Grammar Correction Only
```
POST /correct-grammar
Body: {"text": "text with grammar errors"}
```

## 🚨 Troubleshooting

### Backend Issues

**"Module not found" errors:**
```bash
pip install -r requirements.txt
```

**NLTK data missing:**
The server will automatically download required NLTK data on first run.

**LanguageTool errors:**
The app will fall back to TextBlob if LanguageTool fails to load.

### React Native Issues

**"Network request failed":**
1. Make sure Python server is running
2. Check if you're using the correct IP address for physical devices
3. Ensure your device and computer are on the same network

**API timeout:**
The app includes fallback processing if the backend is unavailable.

### Testing Connection

1. **Test backend directly:**
   ```bash
   curl -X POST http://localhost:5000/process-text \
     -H "Content-Type: application/json" \
     -d '{"text": "This is a complex sentence that requires simplification."}'
   ```

2. **Check React Native logs:**
   - Look for network errors in the Metro bundler console
   - Check device logs for API call failures

## 🔄 Development Workflow

1. **Start Python backend:**
   ```bash
   cd backend
   python start_server.py
   ```

2. **Start React Native app:**
   ```bash
   npm start
   ```

3. **Test the flow:**
   - Enter text in the app
   - Watch the processing screen
   - Verify results match your Python implementation

## 📊 Features Connected

✅ **Text Simplification** - Uses your `simplify.py` with full NLP processing  
✅ **Grammar Correction** - Uses your `grammar_corrector.py` with LanguageTool  
✅ **Readability Scoring** - Uses `textstat` for Flesch Reading Ease scores  
✅ **Word Frequency Analysis** - Uses `wordfreq` for better synonym selection  
✅ **Protected Phrases** - Preserves technical terms and proper nouns  
✅ **Fallback Processing** - Works offline if backend is unavailable  

## 🌟 Next Steps

1. **Deploy Backend**: Consider deploying to Heroku, AWS, or Google Cloud
2. **Add Authentication**: Implement user accounts and API keys
3. **Batch Processing**: Add support for multiple texts
4. **Custom Models**: Train custom simplification models
5. **Analytics**: Track usage and improvement metrics