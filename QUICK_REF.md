# IndiAI - Developer Quick Reference

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure paths in app.py (lines 29-33)
# Update MODEL_PATH and LLAMAFILE_EXECUTABLE

# 3. Run
python app.py

# Visit: http://127.0.0.1:5000
```

---

## 📁 Project Structure

```
backend/
├── __init__.py           # Package marker
├── app.py               # Main Flask app (routes, logic)
├── llm_service.py       # LLM/Llamafile interface
├── ocr_service.py       # OCR with post-processing
├── memory.py            # Conversation memory (sliding window)
├── safety.py            # Input/output validation
└── export.py            # Multi-format export (JSON, PDF, etc.)

frontend/
├── index.html           # UI template
├── style.css            # Styling
└── script.js            # Client-side logic

requirements.txt         # Dependencies
README.md                # Full documentation
DEPLOYMENT.md            # Setup guide
PROJECT_SUMMARY.md       # Technical highlights
indiai.log               # Auto-generated logs
```

---

## 🔧 Key Files & What They Do

### app.py (Main Application)
```python
# Configuration
CONFIG = {...}                          # Model paths, memory settings

# Services
llm_service = LLMService(...)          # Chat with Llama
memory = ConversationMemory(...)       # Conversation history
safety_checker = SafetyChecker(...)    # Input validation

# Routes
@app.route("/api/chat")                # POST: Send message
@app.route("/api/image")               # POST: Upload & analyze file
@app.route("/api/export")              # GET: Export conversation
@app.route("/api/clear")               # POST: Clear history
@app.route("/api/memory")              # GET: Memory stats
@app.route("/api/health")              # GET: Server health
```

### llm_service.py
```python
class LLMService:
    def start()                    # Start Llamafile server
    def is_llamafile_running()    # Check if server is alive
    def wait_for_ready()          # Wait for initialization
    def query()                   # Send prompt, get response
```

**Usage:**
```python
response = llm_service.query(
    prompt="Your question",
    mode="chat",              # chat, document_analysis, image_ocr, code_assistant
    max_tokens=512,
    temperature=0.7
)
```

### ocr_service.py
```python
class OCRService:
    def extract_from_file()       # Extract text from image/PDF
    def post_process()            # Clean and structure text
    def detect_table_pattern()    # Check if text contains tables
    def clean_ai_response()       # Remove special tokens
```

**Usage:**
```python
text, file_type = OCRService.extract_from_file(file_obj)
processed = OCRService.post_process(text)
```

### memory.py
```python
class ConversationMemory:
    def add_message()             # Add user/assistant message
    def get_context_window()      # Get context for prompt
    def should_summarize()        # Check if summarization needed
    def summarize_old_context()   # Condense older turns
    def clear()                   # Reset conversation
    def export_history()          # Get full history
```

**Usage:**
```python
memory.add_message("User", "Hello")
context = memory.get_context_window()  # Use in prompt
```

### safety.py
```python
class SafetyChecker:
    def validate_message()        # Check message for issues
    def validate_file()          # Check file size/type
    def validate_ocr_result()    # Check extracted text
    def is_sensitive_content()   # Detect harmful keywords
```

**Usage:**
```python
is_valid, error = safety_checker.validate_message(msg)
if not is_valid:
    return error  # User-friendly message
```

---

## 🎯 Common Tasks

### Adding a New Task Mode

1. Update `llm_service.py` (add system prompt):
```python
SYSTEM_PROMPTS = {
    "chat": "...",
    "my_mode": "Your custom prompt here"
}
```

2. Update `app.py` (validate mode):
```python
if mode not in ["chat", "document_analysis", "image_ocr", "code_assistant", "my_mode"]:
    mode = "chat"
```

3. Update `frontend/script.js`:
```javascript
const taskModes = {
    'my_mode': { name: '🎨 My Mode', description: '...', icon: 'fa-icon' }
}
```

### Adjusting Response Quality

In `app.py`, modify `/api/chat` endpoint:
```python
llm_service.query(
    prompt=prompt,
    max_tokens=256,        # Lower = faster but shorter
    temperature=0.3        # Lower = more factual, higher = more creative
)
```

### Changing Memory Size

In `app.py`:
```python
memory = ConversationMemory(max_recent_turns=8)  # Was 6
```

- **4-5 turns:** Faster, less context
- **6-8 turns:** Balanced (default)
- **10+ turns:** More context, slower

### Adding a New API Endpoint

```python
# In app.py
@app.route("/api/my-endpoint", methods=["GET", "POST"])
def my_endpoint():
    """Your endpoint description."""
    try:
        # Your logic here
        return jsonify({"data": result})
    except Exception as e:
        logger.error(f"Error: {e}")
        return jsonify({"error": str(e)}), 500
```

### Debugging Issues

1. **Check logs:**
   ```bash
   tail -f indiai.log
   ```

2. **Enable debug mode:**
   ```python
   # In app.py, change level to DEBUG
   logging.basicConfig(level=logging.DEBUG)
   ```

3. **Test endpoints with curl:**
   ```bash
   curl -X POST http://127.0.0.1:5000/api/chat \
     -H "Content-Type: application/json" \
     -d '{"message":"test","mode":"chat"}'
   ```

---

## 📊 API Reference

### POST /api/chat
```json
Request:
{
  "message": "Your question",
  "mode": "chat"  // Optional
}

Response:
{
  "reply": "Assistant response",
  "error": false
}
```

### POST /api/image
```
Content-Type: multipart/form-data

Form data:
- image: <file>
- question: "Your question" (optional)

Response:
{
  "reply": "Analysis result",
  "error": false
}
```

### GET /api/export?format=markdown
```json
Response:
{
  "format": "markdown",
  "content": "# Conversation\n...",
  "filename": "conversation_20241214_103045.md"
}
```

### GET /api/health
```json
Response:
{
  "status": "healthy",
  "timestamp": "2024-12-14T10:30:45.123456",
  "model_running": true,
  "stats": {
    "total_queries": 42,
    "memory": {...}
  }
}
```

### POST /api/clear
```json
Response:
{
  "success": true,
  "message": "Conversation cleared."
}
```

---

## 🐛 Common Errors & Fixes

| Error | Cause | Fix |
|-------|-------|-----|
| `Llamafile executable not found` | Wrong path | Update `MODEL_PATH` in app.py |
| `Tesseract not accessible` | Not installed | Install Tesseract & update path |
| `Port 5000 already in use` | Another process using it | Change port or kill process |
| `Model request timeout` | Slow inference | Reduce `max_tokens` |
| `No readable text found` | Unclear image | Use clearer image |
| `Connection error` | Server crashed | Check logs, restart |

---

## ⚡ Performance Tips

### Make It Faster
```python
# Reduce tokens
max_tokens=256  # was 512

# Reduce memory
max_recent_turns=4  # was 6

# Lower temperature for speed
temperature=0.3  # was 0.7
```

### Make It Better (Slower)
```python
# Increase tokens
max_tokens=768  # more detailed

# Increase memory
max_recent_turns=10  # more context

# Higher temperature
temperature=0.8  # more varied
```

---

## 📚 Code Examples

### Using Conversation Memory
```python
from backend.memory import ConversationMemory

memory = ConversationMemory(max_recent_turns=6)

# Add messages
memory.add_message("User", "What is AI?")
memory.add_message("Assistant", "AI is...")

# Get context for prompt
context = memory.get_context_window()
# Returns: "User: What is AI?\nAssistant: AI is...\n..."

# Check if summarization needed
if memory.should_summarize():
    memory.summarize_old_context()

# Export
history = memory.export_history()
# Returns: [{"role": "User", "content": "...", "timestamp": "..."}, ...]
```

### Using Safety Checker
```python
from backend.safety import SafetyChecker

checker = SafetyChecker()

# Validate message
is_valid, error = checker.validate_message(user_input)
if not is_valid:
    return {"error": error}

# Validate file
is_valid, error, ftype = checker.validate_file(file_obj)
if not is_valid:
    return {"error": error}
```

### Using LLM Service
```python
from backend.llm_service import LLMService

llm = LLMService(model_path="...", executable_path="...")

# Start server
llm.start()

# Query
response = llm.query(
    prompt="What is machine learning?",
    mode="chat",
    max_tokens=512,
    temperature=0.7
)

# Check stats
stats = llm.get_stats()
```

---

## 🔍 Testing Checklist

- [ ] Chat works with different modes
- [ ] File upload with OCR works
- [ ] Export in all formats works
- [ ] Conversation memory clears properly
- [ ] Error messages are helpful
- [ ] No errors in `indiai.log`
- [ ] API responds in reasonable time
- [ ] Health endpoint works
- [ ] File size validation works
- [ ] Sensitive content filtering works

---

## 📋 Deployment Checklist

- [ ] Install Python 3.8+
- [ ] Install Tesseract
- [ ] Download Llamafile & model
- [ ] Update paths in `app.py`
- [ ] Install `requirements.txt`
- [ ] Test in browser
- [ ] Check `indiai.log` for errors
- [ ] Export works
- [ ] Clear conversation works
- [ ] All modes respond

---

## 🚀 Next Steps

1. **Short term:**
   - Add database for history
   - Implement user auth
   - Add rate limiting

2. **Medium term:**
   - Web deployment (Docker)
   - User statistics
   - Custom model support

3. **Long term:**
   - Mobile app
   - API marketplace
   - Team collaboration

---

## 💬 Support

**Something broken?**
1. Check `indiai.log`
2. Search error in DEPLOYMENT.md
3. Test endpoint with curl
4. Check GitHub issues (if shared)

**Want to contribute?**
1. Create feature branch
2. Test thoroughly
3. Update docs
4. Submit PR

---

## 📖 Documentation Map

| Document | Purpose |
|----------|---------|
| README.md | Full documentation & features |
| DEPLOYMENT.md | Setup, config, troubleshooting |
| PROJECT_SUMMARY.md | Technical highlights & interview prep |
| QUICK_REF.md | This file - quick lookup |

---

**Happy coding! 🎉**

Remember: *Clean code is readable code. Readable code is maintainable code.*
