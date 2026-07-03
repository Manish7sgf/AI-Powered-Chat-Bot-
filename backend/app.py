"""
IndiAI Backend - Flask Application
Main entry point with refactored modular architecture
"""
from flask import Flask, request, jsonify, render_template, send_file
import logging
import os
import sys
from datetime import datetime

from llm_service import LLMService, LLMConfig
from ocr_service import OCRService
from safety import SafetyChecker
from memory import ConversationMemory
from export import ExportManager

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('indiai.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__, template_folder='../frontend', static_folder='../frontend')

# ========================
# 🔹 Configuration
# ========================
CONFIG = {
    "MODEL_PATH": r"E:\LLM Models\Llama-3.2-3B-Instruct.Q6_K.gguf",
    "LLAMAFILE_EXECUTABLE": r"E:\LLM Models\Llama-3.2-3B-Instruct.Q6_K.llamafile.exe",
    "MAX_HISTORY_TURNS": 6,
    "ENABLE_STREAMING": True
}

# ========================
# 🔹 Initialize Services
# ========================
llm_service = LLMService(CONFIG["MODEL_PATH"], CONFIG["LLAMAFILE_EXECUTABLE"])
memory = ConversationMemory(max_recent_turns=CONFIG["MAX_HISTORY_TURNS"])
safety_checker = SafetyChecker()
# ========================
# 🔹 Error Handlers & Utilities
# ========================
@app.errorhandler(400)
def bad_request(error):
    return jsonify({"error": "Invalid request. Please check your input."}), 400

@app.errorhandler(413)
def request_entity_too_large(error):
    return jsonify({"error": "File too large. Maximum 10MB allowed."}), 413

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {error}")
    return jsonify({"error": "The server encountered an error. Please try again."}), 500

# ========================
# 🔹 Routes
# ========================

@app.route("/")
def index():
    """Serve main UI."""
    return render_template("index.html")

@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "model_running": llm_service.is_llamafile_running(),
        "stats": {
            "total_queries": llm_service.get_stats()["total_queries"],
            "memory": memory.get_stats()
        }
    })

@app.route("/api/chat", methods=["POST"])
def chat():
    """
    Chat endpoint with conversation memory.
    
    Expected JSON:
    {
        "message": "user message",
        "mode": "chat|document_analysis|image_ocr|code_assistant"
    }
    """
    try:
        data = request.get_json(force=True)
        user_message = data.get("message", "").strip()
        mode = data.get("mode", "chat").lower()
        
        # Validate mode
        if mode not in ["chat", "document_analysis", "image_ocr", "code_assistant"]:
            mode = "chat"
        
        # Validate message
        is_valid, error_msg = safety_checker.validate_message(user_message)
        if not is_valid:
            return jsonify({"reply": error_msg, "error": True})
        
        # Add to memory
        memory.add_message("User", user_message)
        
        # Get context window with memory
        context = memory.get_context_window()
        
        # Build intelligent prompt based on mode
        if mode == "code_assistant":
            # Detect if it's a debugging question
            is_debug = any(keyword in user_message.lower() for keyword in ['error', 'bug', 'debug', 'fix', 'wrong', 'not working', 'issue', 'fail', 'crash', 'exception', 'traceback'])
            prompt = f"{context}\nUser: {user_message}\n\nContext: This is a CODE ANALYSIS request. {'The user is debugging an issue - provide diagnostic steps.' if is_debug else 'Provide expert code guidance.'}\n\nAssistant:"
        else:
            prompt = f"{context}\nUser: {user_message}\nAssistant:"
        
        # Determine temperature based on mode
        temperature = 0.5 if mode == "code_assistant" else 0.7  # Lower temp for code = more focused
        max_tokens = 1024 if mode == "code_assistant" else 512  # More tokens for detailed code explanations
        
        # Query LLM
        logger.info(f"[Query] Mode: {mode}, IsDebug: {mode == 'code_assistant' and 'debug' in user_message.lower()}, Tokens: {len(prompt.split())}")
        response = llm_service.query(
            prompt=prompt,
            mode=mode,
            max_tokens=max_tokens,
            temperature=temperature,
            stream=False
        )
        
        if not response:
            return jsonify({"reply": "⚠️ Model didn't generate a response. Try rephrasing.", "error": True})
        
        # Clean response
        cleaned_response = OCRService.clean_ai_response(response)
        
        # Add to memory
        memory.add_message("Assistant", cleaned_response)
        
        # Auto-summarize if needed
        if memory.should_summarize():
            memory.summarize_old_context()
        
        logger.info(f"[Response] {len(cleaned_response)} chars, Mode: {mode}")
        return jsonify({"reply": cleaned_response, "error": False})
    
    except Exception as e:
        logger.exception(f"Chat error: {e}")
        return jsonify({
            "reply": "❌ An unexpected error occurred. Please try again.",
            "error": True
        }), 500

@app.route("/api/image", methods=["POST"])
def image_analysis():
    """
    File analysis endpoint - handles any file type.
    
    Supports: Images (PNG/JPG), PDFs, Word docs, Excel sheets, PowerPoint,
    Text files, CSV, JSON, XML, HTML, and more.
    Extracts text and provides AI analysis.
    """
    try:
        file = request.files.get("image")
        user_question = request.form.get("question", "").strip()
        
        # Validate file
        is_valid, error_msg, file_type = safety_checker.validate_file(file)
        if not is_valid:
            return jsonify({"reply": error_msg, "error": True})
        
        # Extract text from file
        extracted_text, detected_type = OCRService.extract_from_file(file)
        
        # Validate extracted text
        is_valid, error_msg = safety_checker.validate_ocr_result(extracted_text)
        if not is_valid:
            return jsonify({"reply": error_msg, "error": True})
        
        logger.info(f"[File Analysis] Type: {detected_type}, File: {file.filename}, Extracted: {len(extracted_text)} chars")
        
        # Build context-aware prompt
        if user_question:
            prompt = f"""The user uploaded a {detected_type} file ({file.filename}) and asked: "{user_question}"

Here's the text extracted from the file:
---
{extracted_text[:2000]}
---

Answer their question based on this content."""
        else:
            prompt = f"""Analyze and summarize this {detected_type} file content from '{file.filename}':
---
{extracted_text[:2000]}
---

Provide a helpful summary and key points."""
        
        # Add to memory
        memory.add_message("User", f"[{detected_type.upper()}: {file.filename}] {user_question if user_question else 'Analyze this file'}")
        
        # Query model
        response = llm_service.query(
            prompt=prompt,
            mode="document_analysis",
            max_tokens=512
        )
        
        if not response:
            return jsonify({"reply": "⚠️ Couldn't analyze the file. Try with clearer content.", "error": True})
        
        cleaned_response = OCRService.clean_ai_response(response)
        memory.add_message("Assistant", cleaned_response)
        
        logger.info(f"[File Analysis] Completed for {file.filename}")
        return jsonify({"reply": cleaned_response, "error": False})
    
    except Exception as e:
        logger.exception(f"Image analysis error: {e}")
        return jsonify({"reply": "❌ Error processing file. Please try again.", "error": True}), 500

@app.route("/api/clear", methods=["POST"])
def clear_memory():
    """Clear conversation memory."""
    try:
        memory.clear()
        logger.info("[Memory] Cleared by user")
        return jsonify({"success": True, "message": "Conversation cleared."})
    except Exception as e:
        logger.error(f"Clear error: {e}")
        return jsonify({"success": False}), 500

@app.route("/api/memory", methods=["GET"])
def get_memory_stats():
    """Get memory statistics."""
    return jsonify({
        "stats": memory.get_stats(),
        "history_length": len(memory.conversation_history)
    })

@app.route("/api/export", methods=["GET"])
def export_conversation():
    """
    Export conversation history in multiple formats.
    
    Query params:
    - format: 'json' (default), 'markdown', 'text', 'pdf', 'docx'
    """
    try:
        format_type = request.args.get("format", "json").lower()
        history = memory.export_history()
        
        if not history:
            return jsonify({"error": "No conversation to export"}), 400
        
        if format_type == "markdown":
            content = ExportManager.export_as_markdown(history)
            return jsonify({
                "format": "markdown",
                "content": content,
                "filename": f"conversation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
            })
        
        elif format_type == "text":
            content = ExportManager.export_as_text(history)
            return jsonify({
                "format": "text",
                "content": content,
                "filename": f"conversation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            })
        
        elif format_type == "pdf":
            try:
                buffer = ExportManager.export_as_pdf(history)
                return send_file(
                    buffer,
                    mimetype="application/pdf",
                    as_attachment=True,
                    download_name=f"conversation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                )
            except ImportError as e:
                logger.warning(f"PDF export not available: {e}")
                return jsonify({"error": str(e)}), 501
        
        elif format_type == "docx":
            try:
                buffer = ExportManager.export_as_docx(history)
                return send_file(
                    buffer,
                    mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    as_attachment=True,
                    download_name=f"conversation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
                )
            except ImportError as e:
                logger.warning(f"Word export not available: {e}")
                return jsonify({"error": str(e)}), 501
        
        else:  # json (default)
            return jsonify({
                "format": "json",
                "content": history,
                "filename": f"conversation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            })
    
    except Exception as e:
        logger.error(f"Export error: {e}")
        return jsonify({"error": "Failed to export conversation"}), 500

# ========================
# 🔹 Main
# ========================
if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("🚀 Starting IndiAI Server")
    logger.info("=" * 60)
    
    # Start LLM service
    if not llm_service.start():
        logger.warning("⚠️  LLM service failed to start. Chat may not work.")
    
    # Run Flask
    app.run(debug=True, use_reloader=False, host="127.0.0.1", port=5000)

