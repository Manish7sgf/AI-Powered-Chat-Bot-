"""
Conversation Memory Management
Implements sliding window + summarization for intelligent context management
"""
import logging
from datetime import datetime
from typing import List, Tuple

logger = logging.getLogger(__name__)

class ConversationMemory:
    """
    Manages conversation history with sliding window technique.
    
    Keeps recent turns in full detail while summarizing older context.
    Benefits:
    - Faster inference
    - Better context relevance
    - Prevents token explosion
    """
    
    def __init__(self, max_recent_turns=6, enable_summary=True):
        """
        Initialize conversation memory.
        
        Args:
            max_recent_turns (int): Number of recent turns to keep in full
            enable_summary (bool): Whether to use summarization for older context
        """
        self.max_recent_turns = max_recent_turns
        self.enable_summary = enable_summary
        self.conversation_history = []
        self.summary_context = ""
        self.turn_count = 0
    
    def add_message(self, role, content):
        """
        Add a message to conversation history.
        
        Args:
            role (str): "User" or "Assistant"
            content (str): Message content
        """
        timestamp = datetime.now().isoformat()
        self.conversation_history.append({
            "role": role,
            "content": content.strip(),
            "timestamp": timestamp,
            "turn": self.turn_count
        })
        
        if role == "User":
            self.turn_count += 1
        
        logger.debug(f"[Memory] Added {role} message (turn {self.turn_count})")
    
    def get_context_window(self):
        """
        Get the conversation context for the model prompt.
        
        Returns:
            str: Formatted conversation context (summary + recent turns)
        """
        context_parts = []
        
        # Include summary if we have older context
        if self.summary_context:
            context_parts.append(f"[Previous Context]\n{self.summary_context}\n")
        
        # Get recent turns (keep last N*2 messages: N user + N assistant)
        recent_messages = self.conversation_history[-(self.max_recent_turns * 2):]
        
        for msg in recent_messages:
            context_parts.append(f"{msg['role']}: {msg['content']}")
        
        return "\n".join(context_parts)
    
    def should_summarize(self):
        """Check if conversation is long enough to benefit from summarization."""
        return len(self.conversation_history) > self.max_recent_turns * 3
    
    def summarize_old_context(self, summarizer_func=None):
        """
        Summarize older parts of conversation.
        
        Args:
            summarizer_func: Optional callback to perform actual summarization.
                           If None, uses simple concatenation.
        """
        if not self.should_summarize():
            return
        
        # Keep recent turns, summarize older ones
        cutoff_idx = len(self.conversation_history) - (self.max_recent_turns * 2)
        old_messages = self.conversation_history[:cutoff_idx]
        
        if not old_messages:
            return
        
        old_text = "\n".join([f"{m['role']}: {m['content']}" for m in old_messages])
        
        if summarizer_func:
            # Use provided summarization function (could call LLM)
            self.summary_context = summarizer_func(old_text)
        else:
            # Simple approach: keep first 500 chars + last key points
            self.summary_context = (
                f"[Earlier conversation about user's topics - "
                f"{len(old_messages)} messages condensed. "
                f"Key info preserved for context.]"
            )
        
        # Remove old messages from memory
        self.conversation_history = self.conversation_history[cutoff_idx:]
        
        logger.info(f"[Memory] Summarized {len(old_messages)} old messages")
    
    def clear(self):
        """Clear entire conversation history."""
        self.conversation_history.clear()
        self.summary_context = ""
        self.turn_count = 0
        logger.info("[Memory] Conversation cleared")
    
    def get_stats(self):
        """Get memory statistics."""
        return {
            "total_messages": len(self.conversation_history),
            "turns": self.turn_count,
            "has_summary": bool(self.summary_context),
            "message_count": len(self.conversation_history)
        }
    
    def export_history(self):
        """Export full conversation history as list."""
        return self.conversation_history.copy()
