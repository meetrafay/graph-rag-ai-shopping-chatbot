from loguru import logger
import numpy as np
from langchain.schema import Document

from rag.parse_user_query import QueryParser
from utils.llm import LLMService
from utils.memory import ConversationalMemory
from rag.response_generator import ResponseGenerator
from utils.dependencies import ResourceContainer



class HybridRetriever:
    """
    Optimized Hybrid Retriever:
    - FAISS for semantic recall (product name + details).
    - Neo4j for factual filtering (category, price, etc.).
    - Returns semantic shortlist refined with structured filters.
    """

    def __init__(self):
        # Use shared resources
        self.index = ResourceContainer.faiss_index
        self.id_to_pid = ResourceContainer.id_to_pid
        self.graph = ResourceContainer.neo4j_graph
        self.embeddings = ResourceContainer.embeddings

        # Initialize LLM service and dependent components
        self.llm_service = LLMService()
        self.query_parser = QueryParser(self.llm_service)
        self.response_generator = ResponseGenerator(self.llm_service)

        # Initialize conversation memories
        self.sessions = {}

    def get_or_create_session(self, session_id: str) -> ConversationalMemory:
        """Get existing session or create new one"""
        if session_id not in self.sessions:
            self.sessions[session_id] = ConversationalMemory(session_id)
        return self.sessions[session_id]

    # ----------- Semantic Search (FAISS) -----------
    def semantic_search(self, query: str, k: int = 10):
        """Retrieve top-k candidates from FAISS."""
        try:
            # Ensure embeddings are properly formatted
            query_vec = self.embeddings.embed_query(query)
            query_vec = np.array([query_vec], dtype=np.float32)

            # Search with error handling
            if self.index is None:
                print("⚠️ FAISS index not initialized")
                return [], []

            distances, indices = self.index.search(query_vec, k)
            
            # Filter valid indices and get product IDs
            valid_indices = [(idx, dist) for idx, dist in zip(indices[0], distances[0]) 
                            if idx != -1 and idx in self.id_to_pid]
            
            if not valid_indices:
                print("ℹ️ No matching products found")
                return [], []
                
            pids = [self.id_to_pid[idx] for idx, _ in valid_indices]
            distances = [dist for _, dist in valid_indices]
            
            return pids, distances

        except Exception as e:
            print(f"❌ Error in semantic search: {str(e)}")
            return [], []

    # ----------- Structured Filtering (Neo4j) -----------
    def structured_filter(self, pids: list[int], filters: dict):
        """
        Apply structured filters only on semantic candidates.
        """
        query = """
            MATCH (p:Product)
            WHERE p.product_id IN $pids
            AND ($max_price IS NULL OR p.price <= $max_price)
            AND ($color IS NULL OR p.colors = $color)
            WITH p
            // Category filter (uses index on c.name if provided)
            OPTIONAL MATCH (p)-[:BELONGS_TO]->(c:Category)
            WHERE $category IS NULL OR c.name = $category
            WITH p
            // Size filter (uses index on s.name if provided)
            OPTIONAL MATCH (p)-[:HAS_SIZE]->(s:Size)
            WHERE $size IS NULL OR s.name = $size
            RETURN DISTINCT p {.*} AS product;

        """
        rows = self.graph.query(query, {**filters, "pids": pids})
        return {row["product"]["product_id"]: row["product"] for row in rows}

    # ----------- Hybrid Search -----------
    def search(self, query: str, session_id: str, k: int = 5):
        """Hybrid Search with conversation memory"""
        try:
            # Input validation
            if not query or len(query.strip()) < 2:
                return "Please provide a more specific query."

            # Get or create session
            try:
                memory = self.get_or_create_session(session_id)
                memory.add_user_message(query)
                chat_history = memory.get_context()
            except Exception as e:
                logger.error(f"Session error: {e}")
                chat_history = ""

            # Parse query
            try:
                result = self.query_parser.parse_query(query)
            except Exception as e:
                logger.error(f"Query parsing error: {e}")
                result = {"semantic_query": query, "filters": {}, "out_of_domain": False}

            # Handle greetings and out-of-domain queries
            if result.get("is_greeting") or result.get("out_of_domain"):
                response = self.response_generator.generate_response(
                    query=query,
                    docs=[],
                    chat_history=chat_history,
                    is_greeting=result.get("is_greeting", False),
                    is_out_of_domain=result.get("out_of_domain", False)
                )
                memory.add_ai_message(response)
                return response

            try:
                print("result", result)
                # Semantic search
                pids, distances = self.semantic_search(result["semantic_query"], k * 2)
                print("pids", pids)
                if not pids:
                    return "I couldn't find any products matching your description."

                # Apply filters
                has_filters = any(v is not None for v in result.get("filters", {}).values())
                try:
                    if has_filters:
                        products = self.structured_filter(pids, result["filters"])
                    else:
                        products = self._get_products_by_ids(pids)
                except Exception as e:
                    logger.error(f"Filter error: {e}")
                    products = self._get_products_by_ids(pids)
                print("product ids", products)
                # Build Document results
                docs = []
                for pid, dist in zip(pids, distances):
                    if pid in products:
                        product = products[pid]
                        docs.append(Document(
                            page_content=product.get("name", "Unknown Product"),
                            metadata={"product_id": pid, "score": float(dist), **product}
                        ))

                # Generate response
                response = self.response_generator.generate_response(
                    query=query,
                    docs=docs[:k],
                    chat_history=chat_history
                )
                memory.add_ai_message(response)
                return response

            except Exception as e:
                logger.error(f"Search pipeline error: {e}")
                return "I encountered an error searching for products. Please try again."

        except Exception as e:
            logger.error(f"Global search error: {e}")
            return "I apologize, but I encountered an unexpected error. Please try again."

    # ----------- Helper -----------
    def _get_products_by_ids(self, pids: list[int]):
        """Fetch product details for given product_ids."""
        query = "MATCH (p:Product) WHERE p.product_id IN $pids RETURN p {.*} AS product"
        rows = self.graph.query(query, {"pids": pids})
        return {row["product"]["product_id"]: row["product"] for row in rows}
