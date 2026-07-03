# IndiAI - Deployment & Configuration Guide

## 📋 Quick Start Checklist

- [ ] Install Python 3.8+
- [ ] Install Tesseract OCR
- [ ] Download Llamafile
- [ ] Install Python dependencies
- [ ] Configure paths in `app.py`
- [ ] Run application
- [ ] Test in browser

---

## 🛠️ Installation Steps

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

Optional (for PDF/Word export):
```bash
pip install reportlab python-docx
```

### Step 2: Install Tesseract OCR

#### Windows
1. Download installer: https://github.com/UB-Mannheim/tesseract/wiki
2. Run installer (keep default path: `C:\Program Files\Tesseract-OCR`)
3. Update `backend/ocr_service.py` line 11:
```python
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
```

#### macOS
```bash
brew install tesseract
# Then in ocr_service.py: pytesseract.pytesseract.tesseract_cmd = "/usr/local/bin/tesseract"
```

#### Linux
```bash
sudo apt-get install tesseract-ocr
# Automatic path detection works on Linux
```

### Step 3: Download Llamafile

1. Go to: https://github.com/Mozilla-Ocho/llamafile/releases
2. Download for your OS (Windows: `llamafile.exe`)
3. Download a Llama model (e.g., `Llama-3.2-3B-Instruct.Q6_K.gguf`)
4. Update `app.py` lines 29-33:

```python
CONFIG = {
    "MODEL_PATH": r"E:\LLM Models\Llama-3.2-3B-Instruct.Q6_K.gguf",  # Your model path
    "LLAMAFILE_EXECUTABLE": r"E:\llamafile\llamafile.exe",          # Your llamafile path
    ...
}
```

### Step 4: Run Application

```bash
# Make sure you're in the project root directory
cd path/to/Nchat

# Run the app
python app.py
```

You'll see:
```
🚀 Starting IndiAI Server
✅ Llamafile is ready!
 * Running on http://127.0.0.1:5000
```

Visit: **http://127.0.0.1:5000** in your browser

---

## ⚙️ Configuration Options

### Core Configuration (app.py)

```python
CONFIG = {
    "MODEL_PATH": r"E:\path\to\model.gguf",           # Your model file
    "LLAMAFILE_EXECUTABLE": r"E:\path\to\llamafile.exe",  # Executable
    "MAX_HISTORY_TURNS": 6,                          # Conversation memory size (4-10 recommended)
    "ENABLE_STREAMING": True                         # Token streaming (future)
}
```

### Memory Tuning (app.py line 49)

```python
memory = ConversationMemory(max_recent_turns=6)
```

- **Lower (4-5)**: Faster inference, less context
- **Higher (8-10)**: Better context, slower inference

### Model Parameters (app.py)

In the `/api/chat` endpoint (line ~119):
```python
llm_service.query(
    prompt=prompt,
    mode=mode,
    max_tokens=512,        # Increase for longer responses (256-1024)
    temperature=0.7        # 0.1=factual, 1.0=creative
)
```

### Logging Configuration (app.py lines 17-25)

```python
logging.basicConfig(
    level=logging.INFO,                              # DEBUG, INFO, WARNING, ERROR
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('indiai.log'),
        logging.StreamHandler()
    ]
)
```

---

## 🔍 Troubleshooting

### "Llamafile executable not found"
```
❌ Error: Llamafile executable not found
✅ Solution:
   1. Check LLAMAFILE_EXECUTABLE path in app.py
   2. Verify file exists and is executable
   3. Use absolute path, not relative
```

### "Tesseract not accessible"
```
❌ Error: Tesseract not accessible
✅ Solution:
   1. Install Tesseract (see above)
   2. Update path in backend/ocr_service.py
   3. Restart Python application
```

### "Port 5000 already in use"
```
❌ Error: Address already in use
✅ Solution:
   # Option 1: Kill existing process
   netstat -ano | findstr :5000           (Windows)
   lsof -i :5000                         (macOS/Linux)
   
   # Option 2: Use different port in app.py line 148
   app.run(port=5001)
```

### "Model takes too long / timeouts"
```
❌ Error: Model request timeout
✅ Solutions:
   1. Reduce max_tokens: 512 → 256
   2. Reduce MAX_HISTORY_TURNS: 6 → 4
   3. Use faster temperature: 0.7 → 0.3
   4. Check system RAM (need 4GB+)
```

### "OCR not working on images"
```
❌ Error: No readable text found
✅ Solutions:
   1. Ensure image is clear and well-lit
   2. Check image format (PNG, JPG supported)
   3. Verify Tesseract installation
   4. Increase image resolution
```

---

## 📊 Performance Optimization

### For Faster Responses
```python
# In app.py
llm_service.query(
    max_tokens=256,        # Reduced from 512
    temperature=0.3        # More focused
)
memory = ConversationMemory(max_recent_turns=4)  # Smaller memory
```

### For Better Context
```python
# In app.py
memory = ConversationMemory(max_recent_turns=8)  # Larger memory
llm_service.query(
    max_tokens=768,        # More detailed responses
    temperature=0.7        # Balanced
)
```

### For Offline Optimization
- Use quantized models (Q4, Q5, Q6 - already done with Q6_K)
- Reduce resolution scaling in OCR if needed
- Monitor `indiai.log` for bottlenecks

---

## 🚀 Production Deployment

### Running in Background

#### Windows (PowerShell)
```powershell
# Start in background
Start-Process powershell -ArgumentList "-NoExit", "python app.py" -WindowStyle Minimized

# Or use a batch file (run.bat):
@echo off
python app.py
pause
```

#### macOS/Linux
```bash
# Run in background
nohup python app.py > indiai.log 2>&1 &

# Or use screen
screen -S indiai python app.py
```

### Docker Deployment

Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "app.py"]
```

Build and run:
```bash
docker build -t indiai .
docker run -p 5000:5000 indiai
```

### Using with Reverse Proxy (Nginx)

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## 📈 Monitoring

### Check Logs
```bash
# Live log monitoring
tail -f indiai.log

# Search for errors
grep "ERROR" indiai.log

# Check API response times
grep "completed in" indiai.log
```

### Health Endpoint
```bash
curl http://127.0.0.1:5000/api/health

# Response:
{
  "status": "healthy",
  "timestamp": "2024-12-14T10:30:45.123456",
  "model_running": true,
  "stats": {
    "total_queries": 42,
    "memory": {
      "total_messages": 84,
      "turns": 42,
      "has_summary": false
    }
  }
}
```

### Memory Stats
```bash
curl http://127.0.0.1:5000/api/memory

# Response:
{
  "stats": {
    "total_messages": 10,
    "turns": 5,
    "has_summary": false,
    "message_count": 10
  },
  "history_length": 10
}
```

---

## 🔒 Security Best Practices

### Input Validation (Already Implemented)
- ✅ File size limits (10MB)
- ✅ MIME type checking
- ✅ Sensitive content filtering
- ✅ Message length validation

### Additional Hardening
```python
# In app.py, add rate limiting
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(app, key_func=get_remote_address)

@app.route("/api/chat", methods=["POST"])
@limiter.limit("10/minute")  # 10 requests per minute
def chat():
    ...
```

### Environment Variables
Create `.env` file:
```env
MODEL_PATH=E:\LLM Models\Llama-3.2-3B-Instruct.Q6_K.gguf
LLAMAFILE_EXECUTABLE=E:\llamafile\llamafile.exe
FLASK_ENV=production
FLASK_DEBUG=false
```

Use in app.py:
```python
import os
from dotenv import load_dotenv

load_dotenv()
CONFIG = {
    "MODEL_PATH": os.getenv("MODEL_PATH"),
    "LLAMAFILE_EXECUTABLE": os.getenv("LLAMAFILE_EXECUTABLE"),
    ...
}
```

---

## 🧪 Testing

### API Testing with curl

```bash
# Test chat
curl -X POST http://127.0.0.1:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Hello!", "mode":"chat"}'

# Test health
curl http://127.0.0.1:5000/api/health

# Test export
curl "http://127.0.0.1:5000/api/export?format=json"
```

### Browser DevTools
1. Open http://127.0.0.1:5000
2. Press F12 (DevTools)
3. Go to Network tab
4. Send a message
5. Check request/response

---

## 📚 Additional Resources

- **Llamafile Docs**: https://github.com/Mozilla-Ocho/llamafile
- **Tesseract Docs**: https://github.com/UB-Mannheim/tesseract/wiki
- **Flask Docs**: https://flask.palletsprojects.com/
- **Python Docs**: https://docs.python.org/3/

---

## ❓ FAQ

**Q: Can I use a different model?**  
A: Yes! Any GGUF format model works. Update `MODEL_PATH` in `app.py`.

**Q: How much VRAM do I need?**  
A: Llama 3.2 3B needs 4-6GB. Larger models need more.

**Q: Can I run this on GPU?**  
A: Llamafile supports GPU acceleration. Check their docs.

**Q: Is the data secure?**  
A: Yes! Everything runs locally. No data sent anywhere.

**Q: Can multiple users access simultaneously?**  
A: Current setup is single-user. For multi-user, use database + sessions.

---

**Version:** 1.0.0  
**Last Updated:** December 14, 2024  
**Status:** ✅ Production Ready
