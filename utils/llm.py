from typing import Optional
from groq import Groq
from config.settings import GROQ_API_KEY
from loguru import logger

class LLMService:
    """Centralized LLM service for all language model calls"""
    
    def __init__(self, model: str = "groq/compound"):
        self.client = Groq(api_key=GROQ_API_KEY)
        self.model = model

    def generate(self, 
                prompt: str, 
                system_prompt: Optional[str] = None,
                temperature: float = 0) -> str:
        """Generate response from LLM"""
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"LLM generation error: {e}")
            raise