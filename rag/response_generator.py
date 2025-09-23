from typing import List, Optional
from langchain.schema import Document
from utils.llm import LLMService
from utils.propmts import shopping_greeting_prompt, shopping_assistant_prompt
from loguru import logger

class ResponseGenerator:
    def __init__(self, llm_service: LLMService):
        self.llm = llm_service

    def generate_response(self, query: str, docs: List[Document], chat_history: str = "", is_greeting: bool = False, is_out_of_domain: bool = False) -> str:
        """Generate natural language response"""
        try:
            if is_greeting:
                context = "Greeting context: User is starting a new conversation."
            elif is_out_of_domain:
                context = "Out-of-domain context: User query is not related to shopping."
            else:
                if not docs:
                    return "I couldn't find any products matching your request. Could you try different keywords?"
                
                try:
                    context = self._format_product_context(docs)
                except Exception as e:
                    logger.error(f"Error formatting product context: {e}")
                    return self._generate_fallback_response(docs)


            if is_greeting or is_out_of_domain:
                prompt = shopping_greeting_prompt.format(
                    query=query,
                    context=context,
                    chat_history=chat_history
                )
            else:
                prompt = shopping_assistant_prompt.format(
                    query=query,
                    context=context,
                    chat_history=chat_history
                )
            
            return self.llm.generate(prompt=prompt)

        except Exception as e:
            logger.error(f"Response generation error: {e}")
            return self._generate_fallback_response(docs)

    def _format_product_context(self, docs: List[Document]) -> str:
        """Format product documents into readable context"""
        try:
            return "\n".join(
                f"""
                Product: {doc.metadata.get('name', 'Unknown')}
                Price: ${doc.metadata.get('price', 'N/A')}
                Color: {doc.metadata.get('colors', 'N/A')}
                Details: {doc.metadata.get('product_details', 'N/A')}
                URL: {doc.metadata.get('url', '')}
                Images: {', '.join(doc.metadata.get('image_urls', []))}
                """
                for doc in docs[:3]  # Limit to top 3 results
            )
        except Exception as e:
            logger.error(f"Error formatting individual product: {e}")
            raise

    def _generate_fallback_response(self, docs: List[Document]) -> str:
        """Generate simple response when main generation fails"""
        try:
            if not docs:
                return "I couldn't find any products matching your request."
            
            response = "Here are some products that might interest you:\n"
            for doc in docs[:3]:
                name = doc.metadata.get('name', 'Unknown Product')
                price = doc.metadata.get('price', 'N/A')
                color = doc.metadata.get('colors', '')
                response += f"- {name} in {color} (${price})\n"
            return response
        except Exception as e:
            logger.error(f"Fallback response error: {e}")
            return "I encountered an error processing your request. Please try again."
