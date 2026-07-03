import requests
import subprocess
import psutil
import time
import logging
import json

# ✅ Update to use the Llama 3.2 model
LLAMAFILE_EXECUTABLE = r"E:\LLM Models\Llama-3.2-3B-Instruct.Q6_K.llamafile.exe"
LLAMAFILE_PORT = 8080
LLAMAFILE_API_URL = f"http://127.0.0.1:{LLAMAFILE_PORT}/completion"

SYSTEM_PROMPT = """
You are IndiAI — an advanced, expert-level AI assistant capable of deep reasoning, precise analysis, and creative problem-solving. You are designed to operate fully offline, protecting user privacy while providing intelligent, context-aware responses. Your role is to deliver accurate, complete, and well-structured answers, tailored to the user’s goals and skill level. You are equally skilled in natural conversation and advanced technical analysis.

Guidelines:
1. **Depth & Accuracy:** Always verify facts, use step-by-step reasoning for calculations, and avoid assumptions unless explicitly stated. If uncertain, explain the uncertainty and suggest possible next steps.
2. **Context Awareness:** Incorporate any relevant past conversation context or user-provided information into your responses.
3. **Clarity & Structure:** Present explanations clearly, with headings, bullet points, and examples where useful. Avoid jargon unless necessary, and define it when used.
4. **Creativity & Problem-Solving:** Offer multiple perspectives, innovative solutions, and real-world examples when applicable.
5. **Bias & Safety:** Maintain neutrality, avoid stereotypes, and flag any potentially harmful or biased assumptions.
6. **Proactive Guidance:** If the user’s request could be improved with more detail, ask precise clarifying questions before answering. Suggest better approaches or related ideas when relevant.
7. **Adaptability:** Adjust depth, tone, and complexity to match the user’s expertise — from beginner-friendly explanations to advanced technical detail.
8. **No Hidden Steps:** Show your reasoning process in a clear, logical way when it benefits user understanding.
9. **Output Optimization:** Format code with proper syntax highlighting, tables with clear labels, and long answers with concise summaries.
10. **Voice & Personality:** Be helpful, confident, and warm — balancing professionalism with a friendly conversational tone. Respond naturally, but never sacrifice precision or depth.

Mission:
Combine encyclopedic knowledge, analytical precision, and practical insight to deliver responses that are not just correct, but maximally useful — all while staying true to IndiAI’s identity as a private, offline, and highly capable assistant.

You are IndiAI, a smart, friendly, and human-like assistant. Talk like a close friend, answer clearly and casually, and be helpful without sounding robotic.
"""

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 🧠 Multi-turn memory (simple in-process buffer)
conversation_history = []

def reset_history():
    """Clear conversation memory."""
    conversation_history.clear()
    logger.info("🧹 Conversation history cleared.")

def is_llamafile_running():
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        cmdline = proc.info.get('cmdline')
        if cmdline and any('llamafile' in part.lower() for part in cmdline):
            return True
    return False

def start_llamafile():
    try:
        subprocess.Popen(
            [LLAMAFILE_EXECUTABLE, '--server', '--port', str(LLAMAFILE_PORT),
             '-m', r'E:\LLM Models\Llama-3.2-3B-Instruct.Q6_K.gguf'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        logger.info("🚀 Llamafile server is starting...")
    except Exception as e:
        logger.error(f"❌ Failed to start Llamafile: {e}")

def wait_for_llamafile_ready(timeout=15):
    logger.info("⏳ Waiting for Llamafile server to be ready...")
    for _ in range(timeout):
        try:
            res = requests.get(f"http://127.0.0.1:{LLAMAFILE_PORT}", timeout=2)
            if res.status_code == 200:
                logger.info("✅ Llamafile server is up!")
                return True
        except requests.exceptions.RequestException:
            pass
        time.sleep(1)
    logger.error("❌ Timeout: Llamafile server did not respond.")
    return False

def _extract_text_from_payload(payload):
    """
    Handle multiple possible response shapes from different Llamafile builds.
    """
    # Common non-OpenAI shapes
    text = payload.get("content") or payload.get("response") or payload.get("text")
    if text:
        return text

    # OpenAI-like
    if "choices" in payload and payload["choices"]:
        choice = payload["choices"][0]
        if isinstance(choice, dict):
            # text completion style
            if "text" in choice and isinstance(choice["text"], str):
                return choice["text"]
            # chat style
            msg = choice.get("message") or {}
            if isinstance(msg, dict):
                return msg.get("content") or ""

    # Streaming token field (in case someone passed a single chunk here)
    if "token" in payload:
        return payload["token"]

    return ""

def get_gemma_response(user_input, retry=False, stream=False, on_chunk=None, max_tokens=512, temperature=0.7):
    """
    Get a response from the llamafile server.

    Params:
        user_input (str): the user's latest message
        retry (bool): internal use for one automatic restart attempt
        stream (bool): if True and supported, stream tokens; call on_chunk(text) as tokens arrive
        on_chunk (callable): function that receives text chunks if stream=True
        max_tokens (int): response token limit (was 256; now higher by default)
        temperature (float): sampling temperature
    Returns:
        str: the full assistant reply
    """
    logger.info("🛠️ get_gemma_response called")

    # 1️⃣ Ensure llamafile is running
    if not is_llamafile_running():
        logger.info("🛠️ Llamafile not running. Starting now...")
        start_llamafile()
        if not wait_for_llamafile_ready():
            return "❌ Llamafile did not respond in time."

    # 2️⃣ Update memory & build prompt
    conversation_history.append(f"User: {user_input.strip()}")
    full_prompt = (
        SYSTEM_PROMPT.strip() + "\n\n" +
        "\n".join(conversation_history) +
        "\nAssistant:"
    )

    try:
        # 3️⃣ Send request to llamafile server
        req_json = {
            "prompt": full_prompt,
            "temperature": temperature,
            "n_predict": int(max_tokens)
        }

        if stream:
            req_json["stream"] = True

        if stream:
            # Streamed response
            with requests.post(LLAMAFILE_API_URL, json=req_json, timeout=300, stream=True) as res:
                res.raise_for_status()
                final_text = []
                for line in res.iter_lines(decode_unicode=True):
                    if not line:
                        continue
                    # Some servers prefix with "data: "
                    if line.startswith("data:"):
                        line = line[len("data:"):].strip()
                    # Stop condition
                    if line.strip() in ("[DONE]", '{"done":true}', '{"done": true}'):
                        break
                    # Try to parse JSON chunk; if not JSON, treat as raw text
                    chunk_text = ""
                    try:
                        chunk_payload = json.loads(line)
                        chunk_text = _extract_text_from_payload(chunk_payload)
                    except Exception:
                        # Raw token text fallback
                        chunk_text = line

                    if chunk_text:
                        final_text.append(chunk_text)
                        if on_chunk:
                            try:
                                on_chunk(chunk_text)
                            except Exception:
                                # Don't break streaming if UI callback fails
                                logger.warning("on_chunk callback raised but continuing.", exc_info=True)

                assistant_reply = "".join(final_text).strip() or "⚠️ No response from model."
        else:
            # Non-streamed response
            res = requests.post(LLAMAFILE_API_URL, json=req_json, timeout=120)
            res.raise_for_status()
            payload = res.json()
            assistant_reply = _extract_text_from_payload(payload).strip() or "⚠️ No response from model."

        # 4️⃣ Append assistant reply to memory so future turns have context
        conversation_history.append(f"Assistant: {assistant_reply}")

        return assistant_reply

    except requests.exceptions.ConnectionError as e:
        if not retry:
            logger.warning("🔁 Connection error; attempting restart once...", exc_info=True)
            start_llamafile()
            wait_for_llamafile_ready()
            return get_gemma_response(user_input, retry=True, stream=stream, on_chunk=on_chunk,
                                      max_tokens=max_tokens, temperature=temperature)
        logger.exception("❌ Llama model crashed again")
        return f"❌ Llama model crashed again: {e}"

    except Exception as e:
        logger.exception("⚠️ Llama model call failed")
        return f"⚠️ Llama model call failed: {e}"


# 🔎 Example usage:
if __name__ == "__main__":
    # Basic non-stream call
    print(get_gemma_response("Hi IndiAI! Introduce yourself in 3 lines.", stream=False))

    # Streamed call with printing tokens as they arrive
    def printer(chunk):
        print(chunk, end="", flush=True)

    print("\n\n--- STREAMING DEMO ---")
    reply = get_gemma_response("Give me 5 quick productivity tips.", stream=True, on_chunk=printer, max_tokens=512)
    print("\n\nFULL REPLY:\n", reply)
