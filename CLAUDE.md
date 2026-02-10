# Champions Club AI Agent

## Project Overview
A locally hosted AI agent with RAG capabilities that assists bot creators in defining intent-specific messages for WhatsApp via Double Tick integration.

## Key Decisions Made
- **LLM**: vLLM running locally with GPU (Llama 3.1 8B)
- **Vector Store**: ChromaDB (local, persistent)
- **API**: FastAPI with OpenAPI docs
- **Integration**: Double Tick WhatsApp Business API
- **Deployment**: Self-hosted server with Docker Compose
- **CI/CD**: GitHub Actions

## Architecture Quick Reference
```
User -> Double Tick -> FastAPI -> Agent Core -> RAG -> vLLM -> Response
```

## Important Paths
- `src/main.py` - FastAPI entry point
- `src/agent/core.py` - Main agent orchestrator
- `src/rag/` - RAG pipeline (embeddings, vector store, retriever)
- `src/api/routes/` - API endpoints
- `knowledge_base/` - JSON knowledge files
- `ingestion/` - Data ingestion pipeline

## RAG Configuration (Tunable)
Located in `src/rag/config.py`:
- `top_k`: 5 (documents to retrieve)
- `similarity_threshold`: 0.7
- `chunk_size`: 512
- `chunk_overlap`: 50

## Commands
```bash
# Start development server
uvicorn src.main:app --reload --port 8000

# Start vLLM (requires GPU)
python -m vllm.entrypoints.openai.api_server --model meta-llama/Llama-3.1-8B-Instruct --port 8001

# Index knowledge base
python scripts/index_knowledge.py

# Ingest new data
python scripts/ingest_data.py --source data/file.csv --type scripts

# Run tests
pytest tests/ -v

# Docker deployment
docker-compose up -d
```

## API Endpoints
| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/v1/chat` | POST | Main conversation |
| `/api/v1/intent` | POST | Classify intent |
| `/api/v1/keywords` | POST | Suggest keywords |
| `/api/v1/escalate` | POST | Human handoff |
| `/api/v1/webhook/doubletick` | POST | WhatsApp webhook |
| `/api/v1/admin/ingest` | POST | Ingest data |

## Environment Variables
Required in `.env`:
- `LLM_BASE_URL` - vLLM endpoint (default: http://localhost:8001/v1)
- `DOUBLETICK_API_KEY` - Double Tick API key
- `DOUBLETICK_WEBHOOK_SECRET` - Webhook signature secret
- `API_KEY` - API authentication key

## Knowledge Base Structure
- `entities/` - Champions Club info
- `scripts/` - Response scripts by situation
- `intents/` - Keyword-intent mappings
- `escalations/` - Human handoff rules

## Technology Stack
| Component | Technology |
|-----------|------------|
| API | FastAPI (Python 3.11+) |
| LLM | vLLM + Llama 3.1 8B |
| Vector Store | ChromaDB |
| Embeddings | sentence-transformers/all-MiniLM-L6-v2 |
| Container | Docker + Docker Compose |
| CI/CD | GitHub Actions |

## Server Requirements
| Resource | Minimum | Recommended |
|----------|---------|-------------|
| CPU | 4 cores | 8+ cores |
| RAM | 16GB | 32GB |
| GPU | RTX 3070 (8GB) | RTX 4080 (16GB) |
| Storage | 50GB SSD | 100GB NVMe |

## Current Phase
Phase 1: Foundation - Setting up project structure
