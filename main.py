import json
from config.settings import FAISS_INDEX_PATH, MAPPING_PATH, NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD, GROQ_API_KEY
from graph.build_faiss_index import ProductVectorStore
from graph.link_faiss_ids_to_neo4j import Neo4jLinker
from graph.product_loader import Neo4jProductLoader
from rag.hybrid_retrieval_pipline import HybridRetriever
from utils.dependencies import ResourceContainer
from utils.llm import LLMService


def run_pipeline():

    ResourceContainer.initialize(
        index_path=FAISS_INDEX_PATH,
        mapping_path=MAPPING_PATH,
        neo4j_uri=NEO4J_URI,
        neo4j_user=NEO4J_USERNAME,
        neo4j_pass=NEO4J_PASSWORD,
    )

    loader = Neo4jProductLoader()
    loader.clear_database()
    loader.create_schema()
    loader.load_products_from_csv("data/asos_ecommerce_cleaned.csv", 1000)

    vector_store = ProductVectorStore()
    vector_store.build_index('data/asos_ecommerce_cleaned.csv', 1000)
    vector_store.save_index()
    

    linker = Neo4jLinker()
    # linker.link_faiss_ids(vector_store.id_to_pid)
    file_path = "data/id_to_pid_mapping.json"
    try:
        with open(file_path, 'r') as json_file:
            # Use json.load() to parse the JSON data from the file
            # and store it in a Python variable.
            data_variable = json.load(json_file)

        # Now you can pass the variable as an argument to the function.
        linker.link_faiss_ids(data_variable)

    except FileNotFoundError:
        print(f"Error: The file '{file_path}' was not found.")
    except json.JSONDecodeError:
        print(f"Error: The file '{file_path}' is not a valid JSON file.")


    # Initialize components
    # llm_service = LLMService()
    
    # retriever = HybridRetriever(
        # index_path="data/faiss_index.bin",
        # mapping_path="data/id_to_pid_mapping.json",
        # neo4j_uri=NEO4J_URI,
        # neo4j_user=NEO4J_USERNAME,
        # neo4j_pass=NEO4J_PASSWORD,
        
    # )

    # Test queries
    # queries = [
        # "Hi my name is Rafay",
        # "Can you help me find something?",
        # "I'm looking for a black men jacket",
    # ]
    # 
    # for query in queries:
        # print(f"\n🔎 Query: {query}")
        # response = retriever.search(query, session_id="test_session_1")
        # print("Bot:", response)

if __name__ == "__main__":
    run_pipeline()
