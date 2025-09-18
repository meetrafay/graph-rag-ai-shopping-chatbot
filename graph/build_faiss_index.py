import os
import json
import faiss
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from loguru import logger

class ProductVectorStore:
    """
    A class to build, save, load, and search a FAISS index for product data.

    It uses a SentenceTransformer model to create embeddings from product name and details.
    """
    def __init__(self, model_name="all-MiniLM-L6-v2", index_path="faiss_index.bin", mapping_path="id_to_pid_mapping.json"):
        """
        Initializes the ProductVectorStore.

        Args:
            model_name (str): The name of the SentenceTransformer model to use.
            index_path (str): The file path to save/load the FAISS index.
            mapping_path (str): The file path to save/load the id_to_pid mapping.
        """
        self.model = SentenceTransformer(model_name)
        self.index = None
        self.index_path = index_path
        self.mapping_path = mapping_path
        self.id_to_pid = {}  # mapping FAISS row -> product_id

    def build_index(self, csv_path: str, limit: int = None):
        """
        Builds the FAISS index from product data in a CSV file.

        Args:
            csv_path (str): The path to the CSV file containing product data.
            limit (int, optional): The maximum number of products to index. Defaults to None.
        """
        try:
            df = pd.read_csv(csv_path)
            if limit:
                df = df.head(limit)

            logger.info(f"Building FAISS index from {len(df)} products from {csv_path}")

            texts, ids = [], []
            # Using itertuples is generally faster than iterrows for large datasets
            for row in df.itertuples(index=False):
                # Access columns by name using row.column_name
                canonical_text = f"{row.name} {row.product_details}"
                texts.append(canonical_text)
                ids.append(int(row.product_id))

            # Create embeddings
            logger.info("Generating embeddings...")
            embeddings = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=True)
            logger.info("Embeddings generated.")

            # Build FAISS index
            # Using IndexFlatIP as the model produces normalized embeddings
            dim = embeddings.shape[1]
            self.index = faiss.IndexFlatIP(dim)
            self.index.add(embeddings)
            logger.info("FAISS index built successfully.")

            # Save mapping row -> product_id
            self.id_to_pid = {i: pid for i, pid in enumerate(ids)}
            logger.info("id_to_pid mapping created.")

        except FileNotFoundError:
            logger.error(f"Error: CSV file not found at {csv_path}")
            self.index = None
            self.id_to_pid = {}
        except KeyError as e:
            logger.error(f"Error: Missing required column in CSV: {e}")
            self.index = None
            self.id_to_pid = {}
        except Exception as e:
            logger.error(f"An unexpected error occurred during index building: {e}")
            self.index = None
            self.id_to_pid = {}


    def save_index(self):
        """
        Saves the FAISS index and the id_to_pid mapping to files.
        """
        if self.index is None:
            logger.warning("No index to save.")
            return

        try:
            faiss.write_index(self.index, self.index_path)
            logger.info(f"FAISS index saved to {self.index_path}")
        except IOError as e:
            logger.error(f"Error saving FAISS index to {self.index_path}: {e}")

        try:
            with open(self.mapping_path, 'w') as f:
                json.dump(self.id_to_pid, f)
            logger.info(f"id_to_pid mapping saved to {self.mapping_path}")
        except IOError as e:
            logger.error(f"Error saving id_to_pid mapping to {self.mapping_path}: {e}")