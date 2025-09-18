from langchain_core.chat_history import BaseChatMessageHistory
from langchain_community.chat_message_histories import RedisChatMessageHistory
from langchain_core.prompts import MessagesPlaceholder
from loguru import logger


class ConversationalMemory:
    def __init__(self, session_id: str, redis_url: str = "redis://localhost:6379", ttl: int = 3600):
        """Initialize memory with Redis backend for persistence"""
        try:
            self.message_history = RedisChatMessageHistory(
                session_id=session_id,
                url=redis_url,
                ttl=ttl
            )
        except Exception as e:
            logger.error(f"Failed to initialize Redis: {e}")
            raise
        self.messages_placeholder = MessagesPlaceholder(variable_name="chat_history")

    def add_user_message(self, message: str) -> None:
        """Add a user message to memory"""
        try:
            self.message_history.add_user_message(message)
        except Exception as e:
            logger.error(f"Failed to add user message: {e}")
            raise

    def add_ai_message(self, message: str) -> None:
        """Add an AI message to memory"""
        self.message_history.add_ai_message(message)

    def get_context(self, k: int = 3) -> str:
        """Get last k conversation turns as context"""
        try:
            messages = self.message_history.messages[-k*2:]
            formatted_history = []
            
            for i in range(0, len(messages), 2):
                if i+1 < len(messages):
                    formatted_history.append(
                        f"User: {messages[i].content}\n"
                        f"Assistant: {messages[i+1].content}"
                    )
            
            return "\n\n".join(formatted_history)
        except Exception as e:
            logger.error(f"Failed to get context: {e}")
            return ""  # Return empty context on error