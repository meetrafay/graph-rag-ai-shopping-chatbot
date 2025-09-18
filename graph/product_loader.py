from typing import Any, Dict
import pandas as pd
from loguru import logger
from utils.dependencies import ResourceContainer



class Neo4jProductLoader:
    """
    A class to handle the entire workflow of loading e-commerce product data
    from a CSV into a Neo4j Knowledge Graph.
    """
    def __init__(self):
        # Initialize the Neo4jGraph wrapper
        self.graph = ResourceContainer.neo4j_graph
        
    def create_schema(self):
        """
        Creates constraints and indexes in Neo4j to ensure data integrity
        and speed up future queries. This should be run only once.
        """
        logger.info("Creating constraints and indexes...")
        schema_queries = [
            # Unique constraints to prevent duplicate nodes
            "CREATE CONSTRAINT IF NOT EXISTS FOR (p:Product) REQUIRE p.product_id IS UNIQUE;",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (c:Category) REQUIRE c.name IS UNIQUE;",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (s:Size) REQUIRE s.name IS UNIQUE;",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (cl:Color) REQUIRE cl.name IS UNIQUE;",
            
            # Indexes for faster lookups on frequently accessed properties
            "CREATE INDEX IF NOT EXISTS FOR (p:Product) ON (p.sku);",
            "CREATE INDEX IF NOT EXISTS FOR (p:Product) ON (p.name);",
            "CREATE INDEX IF NOT EXISTS FOR (s:Size) ON (s.name);",
            "CREATE INDEX IF NOT EXISTS FOR (c:Category) ON (c.name);"
        ]
        
        # Use the query method of the Neo4jGraph class
        for query in schema_queries:
            self.graph.query(query)
        logger.info("Schema creation complete.")

    def clear_database(self):
        """
        Removes all nodes and relationships from the database.
        Use with caution.
        """
        logger.info("Clearing all data from the database...")
        self.graph.query("MATCH (n) DETACH DELETE n;")
        logger.info("Database cleared.")

    def _load_product_query(self, row: Dict[str, Any]):
        """
        Constructs the Cypher query and parameters for a single product.
        This function is now called directly within the main loading loop.
        """
        # Clean and preprocess the data
        # Using .get() with a default value to prevent KeyErrors if a column is missing
        product_id = int(row.get('product_id', 0))
        sku = int(row.get('sku', 0))
        sizes = [s.strip() for s in str(row.get('size')).split(',')] if pd.notna(row.get('size')) else []
        
        # Cypher query for MERGE operations
        query = """
        MERGE (p:Product {product_id: $product_id})
        ON CREATE SET
            p.name = $name,
            p.price = toFloat($price),
            p.sku = $sku,
            p.product_details = $product_details,
            p.url = $url,
            p.colors = $color,
            p.image_urls = split($image_urls, ';')
        
        // Relationship to Category
        MERGE (c:Category {name: $category})
        MERGE (p)-[:BELONGS_TO]->(c)
        
        // Relationships to multiple Sizes
        FOREACH (s_name IN $sizes |
            MERGE (s:Size {name: s_name})
            MERGE (p)-[:HAS_SIZE]->(s)
        );
        """
        params = {
            "product_id": product_id, 
            "name": row.get('name', ''), 
            "price": row.get('price', 0), 
            "sku": sku, 
            "product_details": row.get('product_details', ''), 
            "url": row.get('url', ''),
            "color": row.get('color', ''), 
            "image_urls": row.get('image_urls', ''),
            "category": row.get('category', ''), 
            "sizes": sizes
        }
        
        return query, params

    def load_products_from_csv(self, csv_path: str, limit: int = None):
        """
        Main function to load products from a CSV file into Neo4j.
        An optional 'limit' parameter can be used to load a specific number of rows.
        """
        logger.info(f"Loading data from {csv_path}...")
        
        try:
            # Use pandas to read the CSV file
            df = pd.read_csv(csv_path)
        except FileNotFoundError:
            logger.error(f"File not found at {csv_path}. Please check the path.")
            return
            
        # Apply the limit if it is provided
        if limit is not None:
            df = df.head(limit)
            logger.info(f"Loading a limited number of rows: {len(df)}")
            
        count = 0
        for _, row in df.iterrows():
            try:
                # Construct the query and parameters
                query, params = self._load_product_query(row.to_dict())
                # Execute the query for each row
                self.graph.query(query, params)
                count += 1
                if count % 100 == 0:
                    logger.info(f"Loaded {count} products so far...")
            except Exception as e:
                logger.error(f"Failed to load row {row.get('product_id', 'N/A')}: {e}")
            
        logger.info(f"Finished loading {count} products into the database.")