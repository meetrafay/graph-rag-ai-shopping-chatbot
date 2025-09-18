Here’s your README converted into a clean **Markdown architecture doc**, with consistent formatting, proper code blocks, and readable sections:

````markdown
# 🛍️ AI Shopping Assistant with RAG

An intelligent e-commerce chatbot that combines semantic search (FAISS), graph-based filtering (Neo4j), and conversational memory (Redis) to help users find products through natural conversation. Built with **FastAPI**, **Neo4j**, and **Groq LLM**.

---

## 📋 Table of Contents
- [Features](#-features)
- [Architecture](#-architecture)
- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Running the Application](#-running-the-application)
- [API Documentation](#-api-documentation)
- [Project Structure](#-project-structure)
- [Technical Details](#-technical-details)
- [Troubleshooting](#-troubleshooting)

---

## 🌟 Features
- Semantic product search using **FAISS vector similarity**
- Graph-based filtering with **Neo4j**
- Conversational memory using **Redis**
- Modern **Gradio UI** with real-time product previews
- **FastAPI backend** with async support
- Intelligent query understanding with **Groq LLM**
- Production-ready error handling
- Session management
- Image support in chat responses

---

## 🏗️ Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[Gradio UI]
        API[FastAPI Endpoints]
    end

    subgraph "RAG Pipeline"
        QP[Query Parser]
        SS[Semantic Search - FAISS]
        SF[Structured Filter - Neo4j]
        RG[Response Generator]
        LLM[Groq LLM]
    end

    subgraph "Data Layer"
        FAISS[(FAISS Index)]
        Neo4j[(Neo4j Graph DB)]
        Redis[(Redis Memory)]
    end

    UI --> API
    API --> QP
    QP --> LLM
    QP --> SS
    SS --> FAISS
    SS --> SF
    SF --> Neo4j
    SF --> RG
    RG --> LLM
    RG --> Redis
````

---

## 📋 Prerequisites

* Python **3.9+**
* **Neo4j Database**
* **Redis Server**
* **Groq API Key**
* GPU (optional, for faster embeddings)

---

## 🚀 Installation

Clone the repository:

```bash
git clone https://github.com/yourusername/shopping-assistant-rag.git
cd shopping-assistant-rag
```

Create and activate a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
.\venv\Scripts\activate   # Windows
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### Install Neo4j

* Download and install **Neo4j Desktop**
* Create a new database
* Set password and remember credentials

### Install Redis

```bash
# Ubuntu/Debian
sudo apt-get install redis-server

# macOS
brew install redis

# Windows
# Download from https://redis.io/download
```

---

## ⚙️ Configuration

Create a `.env` file with the following:

```env
GROQ_API_KEY=your_groq_api_key
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_password

CSV_FILE_PATH=data/asos_ecommerce_cleaned.csv
MAPPING_PATH=data/id_to_pid_mapping.json
FAISS_INDEX_PATH=data/faiss_index.bin
```

### Initialize the knowledge base:

```bash
python main.py
```

This will:

* Load products into **Neo4j**
* Build **FAISS index**
* Link FAISS IDs with Neo4j

---

## 🎯 Running the Application

Start Redis server:

```bash
redis-server
```

Start Neo4j database:

```bash
neo4j start   # Or use Neo4j Desktop
```

Start the API server:

```bash
python run.py
```

Launch the UI:

```bash
python frontend/chatbot_ui.py
```

Access the chatbot at 👉 [http://localhost:7860](http://localhost:7860)

---

## 📚 API Documentation

* **Swagger UI** → [http://localhost:8000/docs](http://localhost:8000/docs)
* **ReDoc** → [http://localhost:8000/redoc](http://localhost:8000/redoc)

### Example API Usage

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/chat",
    json={
        "query": "show me black jackets under $100",
        "session_id": "user_123"
    }
)
print(response.json())
```

---

## 📁 Project Structure

```
graph_rag_backend/
├── api/                 # FastAPI application
│   ├── app.py          # FastAPI setup
│   ├── models.py       # Pydantic models
│   └── routes.py       # API endpoints
├── config/             # Configuration
│   └── settings.py     # Environment settings
├── data/               # Data files
├── frontend/           # Gradio UI
│   └── chatbot_ui.py   # Chat interface
├── graph/              # Database setup
├── rag/                # RAG pipeline
├── utils/              # Shared utilities
└── README.md
```

---

## 🔧 Technical Details

### RAG Pipeline Components

**1. Query Parser**

* Understands user intent
* Extracts structured filters
* Handles edge cases

**2. Semantic Search**

* FAISS vector similarity
* Sentence transformers
* Efficient nearest neighbor search

**3. Graph Filtering**

* Neo4j Cypher queries
* Complex relationship traversal
* Attribute-based filtering

**4. Response Generation**

* Natural language responses
* Context awareness
* Image and link handling

---

## 🛠️ Troubleshooting

**Common Issues**

* ❌ Neo4j Connection Error
* ❌ FAISS Index Error
* ❌ Redis Connection Error
* ❌ API Error

---

```
