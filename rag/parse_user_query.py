import json
from typing import Any, Dict

from loguru import logger
from utils.llm import LLMService
from utils.propmts import query_parser_prompt

class QueryParser:
    def __init__(self, llm_service: LLMService):
        self.llm = llm_service

    def parse_query(self, query: str) -> Dict[str, Any]:
        """Parse user query into structured format"""
        # Check for greeting patterns
        query_lower = query.lower()
        # is_greeting = any(pattern in query_lower for pattern in greeting_patterns)
        
        # if is_greeting:
        #     return {
        #         "semantic_query": "",
        #         "filters": {},
        #         "out_of_domain": True,
        #         "is_greeting": True
        #     }

        try:
            raw_output = self.llm.generate(
                prompt=f"Query: {query_lower}",
                system_prompt=query_parser_prompt
            )
            parsed = json.loads(raw_output)
        except Exception as e:
            logger.error(f"Query parsing error: {e}")
            parsed = {"semantic_query": query, "filters": {}}

        return parsed
