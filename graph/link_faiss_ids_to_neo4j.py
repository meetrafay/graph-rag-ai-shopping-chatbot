from loguru import logger

from utils.dependencies import ResourceContainer

class Neo4jLinker:
    def __init__(self):
        self.graph = ResourceContainer.neo4j_graph

    def link_faiss_ids(self, id_to_pid: dict):
        for faiss_id, pid in id_to_pid.items():
            self.graph.query(
                """
                MATCH (p:Product {product_id: $pid})
                SET p.faiss_index_id = $fid,
                    p.has_embedding = true
                """,
                {"pid": pid, "fid": faiss_id},
            )
        logger.info("Linked FAISS IDs back to Neo4j")
