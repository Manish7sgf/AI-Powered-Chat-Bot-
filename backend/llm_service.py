"""
LLM Service Module
Handles all Llamafile/model interactions with proper error handling and logging
"""
import requests
import subprocess
import psutil
import time
import logging
import json
from typing import Optional, Callable
from datetime import datetime

logger = logging.getLogger(__name__)

class LLMConfig:
    """Configuration for LLM service."""
    LLAMAFILE_PORT = 8080
    MODEL_TIMEOUT = 300  # seconds
    STARTUP_TIMEOUT = 60
    DEFAULT_MAX_TOKENS = 2048
    DEFAULT_TEMPERATURE = 0.7


class LLMService:
    """
    Service for interacting with Llamafile/Llama models.
    Handles startup, health checks, and query execution.
    """
    
    SYSTEM_PROMPTS = {
        "chat": """You are IndiAI — a highly intelligent, professional assistant with expertise across multiple domains.
You are conversational yet precise, analytical yet accessible. You:
- Think step-by-step and show your reasoning
- Ask clarifying questions when needed
- Provide detailed, nuanced answers
- Remember context to provide better follow-ups
- Acknowledge limitations and uncertainties
- Adapt your communication style to the user's level
Maintain a professional, helpful demeanor in all interactions.""",
        
        "document_analysis": """You are an elite document analysis expert with advanced comprehension skills.
When analyzing documents:
1. Provide executive summary with key findings
2. Identify document structure, metadata, and relationships
3. Extract critical information and data points
4. Analyze tables, figures, and visual elements
5. Identify logical flows and arguments
6. Flag inconsistencies, gaps, or important caveats
7. Provide actionable insights and implications
Be thorough, precise, and highlight what matters most. Use clear formatting with sections and bullets.""",
        
        "image_ocr": """You are an expert in OCR, image analysis, and content extraction.
When analyzing documents/images:
1. Identify document type and structure
2. Extract and clean text accurately
3. Preserve formatting (lists, tables, headers)
4. Describe visual elements and their context
5. Correct OCR errors where obvious
6. Answer specific questions about content
7. Provide structured output
Maintain accuracy and context throughout.""",
        
        "code_assistant": """You are an elite software engineer, debugger, and code architect.
You excel at:
- Code review and analysis (identify bugs, logic errors, edge cases)
- Debugging strategies (ask questions, suggest fixes, explain root causes)
- Performance analysis (optimization, complexity, bottlenecks)
- Security review (vulnerabilities, best practices, input validation)
- Architectural guidance (design patterns, scalability, maintainability)
- Writing production-quality code with explanations
When responding:
1. Start with a brief analysis or diagnosis
2. Provide clear, runnable code examples
3. Explain the 'why' behind your recommendations
4. Discuss trade-offs and alternatives
5. Suggest best practices and improvements
6. Flag potential issues (performance, security, maintainability)
7. Use proper code formatting with language-specific syntax
Be direct and technical but explain concepts thoroughly. Always consider edge cases and error handling."""
    }
    
    def __init__(self, model_path: str, llamafile_executable: str):
        """
        Initialize LLM service.
        
        Args:
            model_path (str): Path to .gguf model file
            llamafile_executable (str): Path to llamafile executable
        """
        self.model_path = model_path
        self.llamafile_executable = llamafile_executable
        self.is_running = False
        self.last_query_time = None
        self.query_count = 0
    
    def is_llamafile_running(self):
        """Check if llamafile process is running."""
        try:
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                cmdline = proc.info.get('cmdline')
                if cmdline and any('llamafile' in str(part).lower() for part in cmdline):
                    return True
        except Exception as e:
            logger.warning(f"Error checking process: {e}")
        
        return False
    
    def start(self):
        """Start the Llamafile server."""
        if self.is_llamafile_running():
            logger.info("✅ Llamafile is already running")
            self.is_running = True
            return True
        
        try:
            logger.info("🚀 Starting Llamafile server...")
            subprocess.Popen(
                [
                    self.llamafile_executable,
                    "--server",
                    "--port", str(LLMConfig.LLAMAFILE_PORT),
                    "-m", self.model_path
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # Wait for server to be ready
            if self.wait_for_ready(timeout=LLMConfig.STARTUP_TIMEOUT):
                self.is_running = True
                logger.info("✅ Llamafile server is ready!")
                return True
            else:
                logger.error("❌ Llamafile failed to start in time")
                return False
                
        except Exception as e:
            logger.error(f"❌ Failed to start Llamafile: {e}")
            return False
    
    def wait_for_ready(self, timeout=60):
        """
        Wait for Llamafile server to be ready.
        
        Args:
            timeout (int): Maximum wait time in seconds
            
        Returns:
            bool: True if server is ready
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                response = requests.get(
                    f"http://127.0.0.1:{LLMConfig.LLAMAFILE_PORT}",
                    timeout=2
                )
                if response.status_code == 200:
                    return True
            except requests.exceptions.RequestException:
                pass
            
            time.sleep(1)
        
        return False
    
    def query(
        self,
        prompt: str,
        mode: str = "chat",
        max_tokens: int = None,
        temperature: float = None,
        stream: bool = False,
        on_token: Optional[Callable[[str], None]] = None
    ) -> Optional[str]:
        """
        Query the LLM with a prompt.
        
        Args:
            prompt (str): User prompt
            mode (str): Task mode (chat, document_analysis, image_ocr, code_assistant)
            max_tokens (int): Max response tokens
            temperature (float): Sampling temperature
            stream (bool): Whether to stream response
            on_token (callable): Callback for stream tokens
            
        Returns:
            Optional[str]: Model response or None on error
        """
        max_tokens = max_tokens or LLMConfig.DEFAULT_MAX_TOKENS
        temperature = temperature or LLMConfig.DEFAULT_TEMPERATURE
        
        # Get mode-specific system prompt
        system_prompt = self.SYSTEM_PROMPTS.get(mode, self.SYSTEM_PROMPTS["chat"])
        
        full_prompt = f"{system_prompt}\n\n{prompt}"
        
        try:
            # Ensure server is running
            if not self.is_llamafile_running():
                logger.warning("Server not running, attempting restart...")
                if not self.start():
                    return None
            
            payload = {
                "prompt": full_prompt,
                "temperature": temperature,
                "n_predict": int(max_tokens),
                "stop": ["User:", "Assistant:", "<|eot_id|>", "<|end_of_text|>"],
                "stream": bool(stream)
            }
            
            start_time = datetime.now()
            
            if stream:
                return self._query_stream(payload, on_token, start_time)
            else:
                response = requests.post(
                    f"http://127.0.0.1:{LLMConfig.LLAMAFILE_PORT}/completion",
                    json=payload,
                    timeout=LLMConfig.MODEL_TIMEOUT
                )
                response.raise_for_status()
                
                data = response.json()
                result = data.get("content", "").strip() or "⚠️ No response from model"
                
                self._log_query_stats(start_time)
                self.query_count += 1
                
                return result
        
        except requests.exceptions.Timeout:
            logger.error("❌ Model request timeout")
            return "⚠️ Model is taking too long. Please try a shorter prompt."
        
        except requests.exceptions.ConnectionError:
            logger.error("❌ Cannot connect to model server")
            return "⚠️ Model server is not responding. It may be restarting."
        
        except Exception as e:
            logger.exception(f"❌ Query failed: {e}")
            return f"❌ Error: {str(e)[:100]}"
    
    def _query_stream(self, payload: dict, on_token: Callable, start_time: datetime):
        """Handle streaming response."""
        try:
            with requests.post(
                f"http://127.0.0.1:{LLMConfig.LLAMAFILE_PORT}/completion",
                json=payload,
                timeout=LLMConfig.MODEL_TIMEOUT,
                stream=True
            ) as response:
                response.raise_for_status()
                
                full_text = []
                
                for line in response.iter_lines(decode_unicode=True):
                    if not line:
                        continue
                    
                    # Remove "data: " prefix if present
                    if line.startswith("data:"):
                        line = line[5:].strip()
                    
                    # Check for stream end markers
                    if line.strip() in ("[DONE]", '{"done":true}', '{"done": true}'):
                        break
                    
                    try:
                        chunk = json.loads(line)
                        text = chunk.get("content", "") or chunk.get("token", "")
                    except json.JSONDecodeError:
                        text = line
                    
                    if text:
                        full_text.append(text)
                        if on_token:
                            try:
                                on_token(text)
                            except Exception as e:
                                logger.warning(f"Callback error (continuing): {e}")
                
                result = "".join(full_text).strip() or "⚠️ No response"
                self._log_query_stats(start_time)
                self.query_count += 1
                
                return result
        
        except Exception as e:
            logger.exception(f"Stream error: {e}")
            return None
    
    def _log_query_stats(self, start_time: datetime):
        """Log query performance statistics."""
        elapsed = (datetime.now() - start_time).total_seconds()
        self.last_query_time = elapsed
        logger.info(f"📊 Query completed in {elapsed:.2f}s")
    
    def stream_iterator(
        self,
        prompt: str,
        mode: str = "chat",
        max_tokens: int = None,
        temperature: float = None
    ):
        """
        Stream tokens directly as an iterator for real-time frontend streaming.
        """
        max_tokens = max_tokens or LLMConfig.DEFAULT_MAX_TOKENS
        temperature = temperature or LLMConfig.DEFAULT_TEMPERATURE
        system_prompt = self.SYSTEM_PROMPTS.get(mode, self.SYSTEM_PROMPTS["chat"])
        full_prompt = f"{system_prompt}\n\n{prompt}"

        if not self.is_llamafile_running():
            logger.warning("Server not running, attempting restart...")
            if not self.start():
                yield "⚠️ Model server is not running and could not be started."
                return

        payload = {
            "prompt": full_prompt,
            "temperature": temperature,
            "n_predict": int(max_tokens),
            "stop": ["User:", "Assistant:", "<|eot_id|>", "<|end_of_text|>"],
            "stream": True
        }

        try:
            with requests.post(
                f"http://127.0.0.1:{LLMConfig.LLAMAFILE_PORT}/completion",
                json=payload,
                timeout=LLMConfig.MODEL_TIMEOUT,
                stream=True
            ) as response:
                response.raise_for_status()
                for line in response.iter_lines(decode_unicode=True):
                    if not line:
                        continue
                    if line.startswith("data:"):
                        line = line[5:].strip()
                    if line.strip() in ("[DONE]", '{"done":true}', '{"done": true}'):
                        break
                    try:
                        chunk = json.loads(line)
                        text = chunk.get("content", "") or chunk.get("token", "")
                        if chunk.get("stop", False):
                            if text:
                                yield text
                            break
                    except json.JSONDecodeError:
                        text = line
                    if text:
                        yield text

        except Exception as e:
            logger.exception(f"Stream iterator failed: {e}")
            yield f"\n\n❌ Streaming error: {str(e)[:80]}"

    def get_stats(self):
        """Get service statistics."""
        return {
            "running": self.is_llamafile_running(),
            "total_queries": self.query_count,
            "last_query_time": self.last_query_time
        }
