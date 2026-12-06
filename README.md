# News Intelligence Platform

An AI-powered news aggregation and semantic search platform built with Python and FastAPI.

## About the Project

News Intelligence Platform collects news articles from multiple RSS sources, processes and stores news data, and allows users to discover relevant articles through semantic search.

The project combines backend development, data processing, database management, and AI-based information retrieval.

## Key Features

- **RSS News Aggregation:** Collects news from multiple RSS feeds.
- **Data Processing:** Processes and stores news information.
- **Semantic Search:** Finds relevant articles based on the meaning of a user's query.
- **Vector Database:** Uses ChromaDB for storing and retrieving vector embeddings.
- **Reranking:** Improves search relevance by reranking retrieved results.
- **Article Extraction:** Retrieves full article content when available.
- **Streaming Results:** Delivers news search results progressively.
- **Web Interface:** Provides a frontend for interacting with the platform.

## Technologies Used

| Category | Technologies |
|---|---|
| Backend | Python, FastAPI |
| Data Processing | Python |
| Database | SQLite |
| Vector Database | ChromaDB |
| Embeddings | Sentence Transformers |
| Reranking | BAAI/bge-reranker-v2-m3 |
| Frontend | HTML, CSS, JavaScript |
| Package Management | uv |

## Project Structure

```text
News-Intelligence-Platform/
│
├── backend/
│   ├── main.py
│   ├── db.py
│   ├── rss_reader.py
│   ├── scraper.py
│   ├── vector_db.py
│   ├── pyproject.toml
│   └── uv.lock
│
├── frontend/
│   ├── index.html
│   └── package-lock.json
│
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Python
- uv package manager

### Installation

1. Clone the repository:

```bash
git clone https://github.com/sevincabbasova/news-intelligence-platform.git
```

2. Navigate to the backend directory:

```bash
cd news-intelligence-platform/backend
```

3. Install dependencies:

```bash
uv sync
```

4. Run the backend:

```bash
uv run uvicorn main:app --reload --port 8002
```

5. Open the frontend interface using `frontend/index.html`.

## Project Goals

This project explores the integration of:

- Backend development
- Data collection and processing
- Database management
- Semantic information retrieval
- AI-powered search systems

## Author

**Sevinj**

Cybersecurity Student | Aspiring BI Engineer

Interested in Business Intelligence, Data Analytics, Python, SQL, and AI.

[GitHub](https://github.com/sevincabbasova) | [LinkedIn](https://www.linkedin.com/in/sevinj-abbasova-31ab69442/)
