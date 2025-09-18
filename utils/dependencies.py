from typing import Optional
import faiss
import json
from langchain_neo4j import Neo4jGraph
from langchain_huggingface import HuggingFaceEmbeddings
from loguru import logger

class ResourceContainer:
    faiss_index: Optional[faiss.IndexFlatL2] = None
    id_to_pid: dict = {}
    neo4j_graph: Optional[Neo4jGraph] = None
    embeddings: Optional[HuggingFaceEmbeddings] = None

    @classmethod
    def initialize(cls, 
                  index_path: str,
                  mapping_path: str,
                  neo4j_uri: str,
                  neo4j_user: str,
                  neo4j_pass: str,
                  embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"):
        """Initialize all shared resources"""
        try:
            # Load FAISS index
            cls.faiss_index = faiss.read_index(index_path)
            logger.info("FAISS index loaded successfully")

            # Load ID mapping
            with open(mapping_path, "r") as f:
                cls.id_to_pid = {int(k): v for k, v in json.load(f).items()}
            logger.info("ID mapping loaded successfully")

            # Initialize Neo4j connection
            cls.neo4j_graph = Neo4jGraph(
                url=neo4j_uri,
                username=neo4j_user,
                password=neo4j_pass
            )
            logger.info("Neo4j connection established")

            # Initialize embeddings model
            cls.embeddings = HuggingFaceEmbeddings(model_name=embedding_model)
            logger.info("Embedding model loaded successfully")

        except Exception as e:
            logger.error(f"Failed to initialize resources: {e}")
            raise

    @classmethod
    def cleanup(cls):
        """Cleanup resources"""
        try:
            if cls.neo4j_graph:
                # Close Neo4j connection if needed
                pass
            logger.info("Resources cleaned up successfully")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")