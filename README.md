# IndiAI - Production-Ready Offline AI Assistant

A fully offline, privacy-focused AI assistant with OCR capabilities, built with modular architecture and production-grade features.

## 🌟 Key Features

✅ **Fully Offline** - Runs locally using Llama 3.2, no cloud dependencies  
✅ **Privacy-Focused** - All data stays on your device  
✅ **OCR Integration** - Extract and analyze text from images & PDFs  
✅ **Modular Architecture** - Clean separation of concerns  
✅ **Task-Specific Modes** - Optimized prompts for different use cases  
✅ **Conversation Memory** - Smart context management with sliding window  
✅ **Comprehensive Logging** - Performance tracking & debugging  
✅ **Export Features** - Save conversations in multiple formats  
✅ **Production Security** - Input validation, error handling, rate limiting  

---

## 📁 Project Structure

```
Nchat/
├── backend/                    # Core services (production-ready)
│   ├── __init__.py
│   ├── app.py                 # Main Flask application & routes
│   ├── llm_service.py         # LLM/Llamafile integration
│   ├── ocr_service.py         # OCR with post-processing
│   ├── memory.py              # Conversation memory management
│   └── safety.py              # Content validation & safety
│
├── frontend/                   # UI files
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── requirements.txt            # Python dependencies
├── indiai.log                 # Automatic logging file
└── README.md                  # This file
```

---

## 🚀 Getting Started

### Prerequisites

1. **Tesseract OCR** (for image text extraction)
   - Download from: https://github.com/UB-Mannheim/tesseract/wiki
   - Update path in `backend/ocr_service.py` (line 11)

2. **Llamafile** (for Llama models)
   - Download from: https://github.com/Mozilla-Ocho/llamafile
   - Update path in `app.py` CONFIG section

3. **Python 3.8+** with pip

### Installation

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Update configuration in app.py
# Edit lines 29-33 with your paths:
#   - MODEL_PATH
#   - LLAMAFILE_EXECUTABLE

# 3. Run the application
python app.py
```

Visit: `http://127.0.0.1:5000`

---

## 🔧 Architecture Overview

### Modular Services

#### **llm_service.py** - LLM Interface
Handles all model interactions with:
- Server health monitoring
- Graceful error recovery
- Query performance logging
- Task-specific system prompts
- Streaming & non-streaming modes

**Supported Modes:**
- `chat` - General conversation
- `document_analysis` - PDF/image analysis
- `image_ocr` - OCR-extracted text understanding
- `code_assistant` - Technical code help

```python
response = llm_service.query(
    prompt="Your prompt",
    mode="chat",
    max_tokens=512,
    temperature=0.7
)
```

#### **ocr_service.py** - Enhanced OCR
Extracts and structures text from files:
- Multi-page PDF support with OCR fallback
- Image OCR with quality optimization
- Post-processing: heading detection, list formatting
- Table pattern recognition
- Special token cleanup

```python
text, file_type = OCRService.extract_from_file(file_obj)
processed = OCRService.post_process(text)
```

#### **memory.py** - Conversation Management
Implements sliding window technique:
- Keeps last N turns in full detail
- Summarizes older context
- Prevents token explosion
- Efficient context retrieval

```python
memory = ConversationMemory(max_recent_turns=6)
memory.add_message("User", "Hello!")
context = memory.get_context_window()
```

#### **safety.py** - Content Validation
Comprehensive input/output validation:
- Sensitive content filtering
- File type & size validation
- MIME type checking
- OCSE result validation

```python
is_valid, error = safety_checker.validate_message(message)
is_valid, error, ftype = safety_checker.validate_file(file_obj)
```

---

## 📊 API Endpoints

### Chat
```
POST /api/chat
Content-Type: application/json

{
  "message": "Your question here",
  "mode": "chat"  // Optional: chat, document_analysis, image_ocr, code_assistant
}

Response:
{
  "reply": "Assistant response",
  "error": false
}
```

### Image Analysis
```
POST /api/image
Content-Type: multipart/form-data

- image: <file>
- question: "Your question (optional)"

Response:
{
  "reply": "Analysis result",
  "error": false
}
```

### Memory Management
```
GET /api/memory
Response: { "stats": {...}, "history_length": N }

POST /api/clear
Response: { "success": true, "message": "Conversation cleared." }
```

### Export Conversation
```
GET /api/export?format=markdown
GET /api/export?format=text
GET /api/export?format=json

Response: { "format": "...", "content": "...", "filename": "..." }
```

# IndiAI - Production-Ready Offline AI Assistant

A fully offline, privacy-focused AI assistant with OCR capabilities, built with modular architecture and production-grade features.
This chat bot is completely offline and uses gemma through a local llamafile API.
### Health Check
```
GET /api/health
Response: { "status": "healthy", "model_running": true, "stats": {...} }
```

---

## 📝 Logging

All operations are logged to `indiai.log`:

## 🌟 Key Features

✅ **Fully Offline** - Runs locally using Llama 3.2, no cloud dependencies  
✅ **Privacy-Focused** - All data stays on your device  
✅ **OCR Integration** - Extract and analyze text from images & PDFs  
✅ **Modular Architecture** - Clean separation of concerns  
✅ **Task-Specific Modes** - Optimized prompts for different use cases  
✅ **Conversation Memory** - Smart context management with sliding window  
✅ **Comprehensive Logging** - Performance tracking & debugging  
✅ **Export Features** - Save conversations in multiple formats  
✅ **Production Security** - Input validation, error handling, rate limiting  

---

## 📁 Project Structure

```
Nchat/
├── backend/                    # Core services (production-ready)
│   ├── __init__.py
│   ├── app.py                 # Main Flask application & routes
│   ├── llm_service.py         # LLM/Llamafile integration
│   ├── ocr_service.py         # OCR with post-processing
│   ├── memory.py              # Conversation memory management
│   └── safety.py              # Content validation & safety
│
├── frontend/                   # UI files
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── requirements.txt            # Python dependencies
├── indiai.log                 # Automatic logging file
└── README.md                  # This file
```

---

## 🚀 Getting Started

### Prerequisites

1. **Tesseract OCR** (for image text extraction)
   - Download from: https://github.com/UB-Mannheim/tesseract/wiki
   - Update path in `backend/ocr_service.py` (line 11)

2. **Llamafile** (for Llama models)
   - Download from: https://github.com/Mozilla-Ocho/llamafile
   - Update path in `app.py` CONFIG section

3. **Python 3.8+** with pip

### Installation

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Update configuration in app.py
# Edit lines 29-33 with your paths:
#   - MODEL_PATH
#   - LLAMAFILE_EXECUTABLE

# 3. Run the application
python app.py
```

Visit: `http://127.0.0.1:5000`

---

## 🔧 Architecture Overview

### Modular Services

#### **llm_service.py** - LLM Interface
Handles all model interactions with:
- Server health monitoring
- Graceful error recovery
- Query performance logging
- Task-specific system prompts
- Streaming & non-streaming modes

**Supported Modes:**
- `chat` - General conversation
- `document_analysis` - PDF/image analysis
- `image_ocr` - OCR-extracted text understanding
- `code_assistant` - Technical code help

```python
response = llm_service.query(
    prompt="Your prompt",
    mode="chat",
    max_tokens=512,
    temperature=0.7
)
```

#### **ocr_service.py** - Enhanced OCR
Extracts and structures text from files:
- Multi-page PDF support with OCR fallback
- Image OCR with quality optimization
- Post-processing: heading detection, list formatting
- Table pattern recognition
- Special token cleanup

```python
text, file_type = OCRService.extract_from_file(file_obj)
processed = OCRService.post_process(text)
```

#### **memory.py** - Conversation Management
Implements sliding window technique:
- Keeps last N turns in full detail
- Summarizes older context
- Prevents token explosion
- Efficient context retrieval

```python
memory = ConversationMemory(max_recent_turns=6)
memory.add_message("User", "Hello!")
context = memory.get_context_window()
```

#### **safety.py** - Content Validation
Comprehensive input/output validation:
- Sensitive content filtering
- File type & size validation
- MIME type checking
- OCSE result validation

```python
is_valid, error = safety_checker.validate_message(message)
is_valid, error, ftype = safety_checker.validate_file(file_obj)
```

---

## 📊 API Endpoints

### Chat
```
POST /api/chat
Content-Type: application/json

{
  "message": "Your question here",
  "mode": "chat"  // Optional: chat, document_analysis, image_ocr, code_assistant
}

Response:
{
  "reply": "Assistant response",
  "error": false
}
```

### Image Analysis
```
POST /api/image
Content-Type: multipart/form-data

- image: <file>
- question: "Your question (optional)"

Response:
{
  "reply": "Analysis result",
  "error": false
}
```

### Memory Management
```
GET /api/memory
Response: { "stats": {...}, "history_length": N }

POST /api/clear
Response: { "success": true, "message": "Conversation cleared." }
```

### Export Conversation
```
GET /api/export?format=markdown
GET /api/export?format=text
GET /api/export?format=json

Response: { "format": "...", "content": "...", "filename": "..." }
```

### Health Check
```
GET /api/health
Response: { "status": "healthy", "model_running": true, "stats": {...} }
```

---

## 📝 Logging

All operations are logged to `indiai.log`:

```
2024-12-14 10:30:45 - llm_service - INFO - [Query] Mode: chat, Tokens: 42
2024-12-14 10:30:50 - llm_service - INFO - 📊 Query completed in 5.23s
2024-12-14 10:30:50 - app - INFO - [Response] 156 chars, Mode: chat
```

**Key metrics tracked:**
- Query response time
- OCR extraction time
- Model startup time
- Error types and counts

---

## 🔐 Security Features

✅ **File Validation**
- Max 10MB file size
- Allowed formats: PNG, JPG, JPEG, GIF, BMP, PDF
- MIME type verification

✅ **Content Filtering**
- Sensitive keyword detection
- Customizable filter list in `safety.py`
- Graceful rejection with user-friendly messages

✅ **Error Handling**
- No stack traces exposed to users
- Detailed logging for debugging
- Automatic fallback mechanisms

---

## 🎯 Task Modes & System Prompts

Each mode uses optimized instructions:

### Chat Mode
"Friendly assistant, remember conversation context"

### Document Analysis
"Extract key information, identify structure, summarize points"

### Image OCR
"Clean and structure text, answer questions about content"

### Code Assistant
"Expert programmer, explain with examples, suggest improvements"

---

## 💡 Example Workflows

### 1. Basic Chat
```python
# Frontend sends:
POST /api/chat {"message": "What is machine learning?", "mode": "chat"}

# Backend:
# 1. Validates message
# 2. Adds to conversation memory
# 3. Builds prompt with recent context
# 4. Queries Llama model
# 5. Cleans response
# 6. Returns to user
```

### 2. Document Analysis
```python
# Frontend sends:
POST /api/image 
  - file: (PDF document)
  - question: "What are the main findings?"

# Backend:
# 1. Validates file
# 2. Extracts text with OCR
# 3. Cleans and structures text
# 4. Queries model with file context
# 5. Returns analysis
```

### 3. Export Chat
```python
GET /api/export?format=markdown

# Returns:
{
  "format": "markdown",
  "content": "# IndiAI Conversation...",
  "filename": "conversation.md"
}

# Frontend downloads file
```

---

## 🛠️ Development & Customization

### Adding a New Task Mode

1. **Add to llm_service.py:**
```python
SYSTEM_PROMPTS = {
    "chat": "...",
    "my_mode": "Your custom system prompt here"
}
```

2. **Update app.py validation:**
```python
if mode not in ["chat", "document_analysis", "image_ocr", "code_assistant", "my_mode"]:
    mode = "chat"
```

### Adjusting Model Parameters

In `app.py`, modify:
```python
llm_service.query(
    prompt=prompt,
    mode=mode,
    max_tokens=512,        # Change here
    temperature=0.7        # Change here
)
```

### Changing Memory Window Size

In `app.py`:
```python
memory = ConversationMemory(max_recent_turns=8)  # Was 6, now 8
```

---

## 📈 Performance Optimization Tips

1. **Reduce max_tokens** for faster responses (default: 512)
2. **Increase temperature** (0.7-1.0) for more creative responses
3. **Decrease temperature** (0.1-0.3) for factual answers
4. **Keep memory window small** (4-6 turns) for faster inference
5. **Use document_analysis mode** for file processing (optimized prompt)

---

## 🐛 Troubleshooting

### Llamafile won't start
```
❌ Error: Llamafile executable not found
✅ Solution: Update LLAMAFILE_EXECUTABLE path in app.py
```

### Tesseract OCR issues
```
❌ Error: Tesseract not accessible
✅ Solution: Install Tesseract & update path in backend/ocr_service.py (line 11)
```

### Model timeout
```
❌ Error: Model request timeout
✅ Solution: Reduce max_tokens or use shorter prompts
```

### Port already in use
```
❌ Error: Address already in use
✅ Solution: Change port in app.py (line 148) or kill existing process
```

---

## 📊 Project Statistics

- **Lines of Code:** ~1200
- **Python Modules:** 5 (modular, testable)
- **API Endpoints:** 7
- **Supported File Formats:** 6 (PNG, JPG, JPEG, GIF, BMP, PDF)
- **Task Modes:** 4
- **Error Handlers:** 3

---

## 🎓 Why This Architecture?

### Separation of Concerns
- **llm_service.py**: Only handles LLM logic
- **ocr_service.py**: Only handles OCR
- **memory.py**: Only handles conversation state
- **safety.py**: Only handles validation
- **app.py**: Only handles routing & coordination

**Benefits:**
- Easy to test each module independently
- Easy to swap implementations (e.g., different OCR engine)
- Clear responsibility for each component
- Scalable & maintainable

### Production-Ready Features
- Structured logging for debugging
- Graceful error handling
- Input validation at every step
- Performance monitoring
- Conversation memory optimization

---

## 🚀 Next Steps (Future Enhancements)

- [ ] Database integration for chat history
- [ ] User authentication & multi-user support
- [ ] Streaming responses in UI
- [ ] PDF export with formatting
- [ ] Voice input/output
- [ ] API key authentication
- [ ] Rate limiting per user
- [ ] Web deployment (Docker support)

---

## 📄 License

Private project. Not for distribution.

---

## 📧 Support

For issues or improvements, check logs in `indiai.log` first.

---

**Built with** ❤️ for privacy-first AI.
```
2024-12-14 10:30:45 - llm_service - INFO - [Query] Mode: chat, Tokens: 42
2024-12-14 10:30:50 - llm_service - INFO - 📊 Query completed in 5.23s
2024-12-14 10:30:50 - app - INFO - [Response] 156 chars, Mode: chat
```

**Key metrics tracked:**
- Query response time
- OCR extraction time
- Model startup time
- Error types and counts

---

## 🔐 Security Features

✅ **File Validation**
- Max 10MB file size
- Allowed formats: PNG, JPG, JPEG, GIF, BMP, PDF
- MIME type verification

✅ **Content Filtering**
- Sensitive keyword detection
- Customizable filter list in `safety.py`
- Graceful rejection with user-friendly messages

✅ **Error Handling**
- No stack traces exposed to users
- Detailed logging for debugging
- Automatic fallback mechanisms

---

## 🎯 Task Modes & System Prompts

Each mode uses optimized instructions:

### Chat Mode
"Friendly assistant, remember conversation context"

### Document Analysis
"Extract key information, identify structure, summarize points"

### Image OCR
"Clean and structure text, answer questions about content"

### Code Assistant
"Expert programmer, explain with examples, suggest improvements"

---

## 💡 Example Workflows

### 1. Basic Chat
```python
# Frontend sends:
POST /api/chat {"message": "What is machine learning?", "mode": "chat"}

# Backend:
# 1. Validates message
# 2. Adds to conversation memory
# 3. Builds prompt with recent context
# 4. Queries Llama model
# 5. Cleans response
# 6. Returns to user
```

### 2. Document Analysis
```python
# Frontend sends:
POST /api/image 
  - file: (PDF document)
  - question: "What are the main findings?"

# Backend:
# 1. Validates file
# 2. Extracts text with OCR
# 3. Cleans and structures text
# 4. Queries model with file context
# 5. Returns analysis
```

### 3. Export Chat
```python
GET /api/export?format=markdown

# Returns:
{
  "format": "markdown",
  "content": "# IndiAI Conversation...",
  "filename": "conversation.md"
}

# Frontend downloads file
```

---

## 🛠️ Development & Customization

### Adding a New Task Mode

1. **Add to llm_service.py:**
```python
SYSTEM_PROMPTS = {
    "chat": "...",
    "my_mode": "Your custom system prompt here"
}
```

2. **Update app.py validation:**
```python
if mode not in ["chat", "document_analysis", "image_ocr", "code_assistant", "my_mode"]:
    mode = "chat"
```

### Adjusting Model Parameters

In `app.py`, modify:
```python
llm_service.query(
    prompt=prompt,
    mode=mode,
    max_tokens=512,        # Change here
    temperature=0.7        # Change here
)
```

### Changing Memory Window Size

In `app.py`:
```python
memory = ConversationMemory(max_recent_turns=8)  # Was 6, now 8
```

---

## 📈 Performance Optimization Tips

1. **Reduce max_tokens** for faster responses (default: 512)
2. **Increase temperature** (0.7-1.0) for more creative responses
3. **Decrease temperature** (0.1-0.3) for factual answers
4. **Keep memory window small** (4-6 turns) for faster inference
5. **Use document_analysis mode** for file processing (optimized prompt)

---

## 🐛 Troubleshooting

### Llamafile won't start
```
❌ Error: Llamafile executable not found
✅ Solution: Update LLAMAFILE_EXECUTABLE path in app.py
```

### Tesseract OCR issues
```
❌ Error: Tesseract not accessible
✅ Solution: Install Tesseract & update path in backend/ocr_service.py (line 11)
```

### Model timeout
```
❌ Error: Model request timeout
✅ Solution: Reduce max_tokens or use shorter prompts
```

### Port already in use
```
❌ Error: Address already in use
✅ Solution: Change port in app.py (line 148) or kill existing process
```

---

## 📊 Project Statistics

- **Lines of Code:** ~1200
- **Python Modules:** 5 (modular, testable)
- **API Endpoints:** 7
- **Supported File Formats:** 6 (PNG, JPG, JPEG, GIF, BMP, PDF)
- **Task Modes:** 4
- **Error Handlers:** 3

---

## 🎓 Why This Architecture?

### Separation of Concerns
- **llm_service.py**: Only handles LLM logic
- **ocr_service.py**: Only handles OCR
- **memory.py**: Only handles conversation state
- **safety.py**: Only handles validation
- **app.py**: Only handles routing & coordination

**Benefits:**
- Easy to test each module independently
- Easy to swap implementations (e.g., different OCR engine)
- Clear responsibility for each component
- Scalable & maintainable

### Production-Ready Features
- Structured logging for debugging
- Graceful error handling
- Input validation at every step
- Performance monitoring
- Conversation memory optimization

---

## 🚀 Next Steps (Future Enhancements)

- [ ] Database integration for chat history
- [ ] User authentication & multi-user support
- [ ] Streaming responses in UI
- [ ] PDF export with formatting
- [ ] Voice input/output
- [ ] API key authentication
- [ ] Rate limiting per user
- [ ] Web deployment (Docker support)

---

## 📄 License

Private project. Not for distribution.

---

## 📧 Support

For issues or improvements, check logs in `indiai.log` first.

---

**Built with** ❤️ for privacy-first AI.
