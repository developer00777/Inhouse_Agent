# Product Requirements Document
## Champions Club AI Agent

### Document Info
| Field | Value |
|-------|-------|
| Version | 1.0 |
| Last Updated | 2026-02-06 |
| Status | Draft |

---

## 1. Executive Summary

### 1.1 Problem Statement
Bot creators at Champions Club need a system to help them define intent-specific messages and keywords for their WhatsApp chatbot. Currently, this requires manual lookup and guesswork, leading to inconsistent customer experiences.

### 1.2 Solution
An AI-powered assistant agent that:
- Suggests appropriate keywords based on user descriptions
- Retrieves relevant scripts and templates from the knowledge base
- Classifies user intents for proper routing
- Escalates to human agents when needed

### 1.3 Success Criteria
- Accurate keyword suggestions (>85% relevance)
- Response time <2 seconds
- Reduced manual lookup time for bot creators
- Consistent customer messaging

---

## 2. Product Overview

### 2.1 Target Users
1. **Bot Creators** - Define intents and keywords for the chatbot
2. **End Users (via WhatsApp)** - Interact with Champions Club chatbot
3. **Administrators** - Manage knowledge base and configurations

### 2.2 Core Value Proposition
Intelligent keyword and intent suggestion powered by RAG, reducing guesswork and ensuring consistent messaging aligned with Champions Club standards.

---

## 3. Functional Requirements

### 3.1 Keyword Suggestion Engine
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-001 | Accept natural language description of user goal | P0 |
| FR-002 | Return top 3-5 relevant keywords | P0 |
| FR-003 | Provide confidence score for suggestions | P1 |
| FR-004 | Include sample script references | P1 |

### 3.2 Intent Classification
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-005 | Classify user messages into predefined intents | P0 |
| FR-006 | Support custom intent definitions | P1 |
| FR-007 | Return confidence scores | P0 |
| FR-008 | Handle multi-intent messages | P2 |

### 3.3 RAG Pipeline
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-009 | Index Champions Club knowledge base | P0 |
| FR-010 | Retrieve relevant context for queries | P0 |
| FR-011 | Support tunable parameters (top_k, threshold) | P1 |
| FR-012 | Re-indexing via API and CLI | P1 |

### 3.4 Escalation Management
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-013 | Detect escalation triggers | P0 |
| FR-014 | Route to human agents | P0 |
| FR-015 | Configurable escalation rules | P1 |
| FR-016 | Preserve conversation context on handoff | P1 |

### 3.5 Double Tick Integration
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-017 | Receive webhook from Double Tick | P0 |
| FR-018 | Validate webhook signatures | P0 |
| FR-019 | Send responses via Double Tick API | P0 |
| FR-020 | Support WhatsApp templates | P2 |

### 3.6 Data Ingestion
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-021 | Ingest CSV/Excel files | P1 |
| FR-022 | Ingest JSON files | P0 |
| FR-023 | Ingest PDF documents | P2 |
| FR-024 | Ingest Word documents | P2 |
| FR-025 | API-based ingestion | P1 |
| FR-026 | CLI-based ingestion | P1 |

---

## 4. Non-Functional Requirements

### 4.1 Performance
| ID | Requirement | Target |
|----|-------------|--------|
| NFR-001 | API response time | <2 seconds (p95) |
| NFR-002 | Throughput | 100 requests/second |
| NFR-003 | vLLM inference latency | <1 second |

### 4.2 Availability
| ID | Requirement | Target |
|----|-------------|--------|
| NFR-004 | Uptime | 99.5% |
| NFR-005 | Graceful degradation | Required |

### 4.3 Security
| ID | Requirement | Target |
|----|-------------|--------|
| NFR-006 | API authentication | API key required |
| NFR-007 | Webhook signature validation | Required |
| NFR-008 | Data at rest encryption | Optional |

### 4.4 Scalability
| ID | Requirement | Target |
|----|-------------|--------|
| NFR-009 | Horizontal scaling | Supported via Docker |
| NFR-010 | Knowledge base size | 10,000+ documents |

---

## 5. Technical Specifications

### 5.1 Technology Stack
| Component | Technology |
|-----------|------------|
| API | FastAPI (Python 3.11+) |
| LLM | vLLM + Llama 3.1 8B |
| Vector Store | ChromaDB |
| Embeddings | sentence-transformers/all-MiniLM-L6-v2 |
| Containerization | Docker + Docker Compose |
| CI/CD | GitHub Actions |

### 5.2 Infrastructure Requirements
| Resource | Minimum | Recommended |
|----------|---------|-------------|
| CPU | 4 cores | 8+ cores |
| RAM | 16GB | 32GB |
| GPU | RTX 3070 (8GB) | RTX 4080 (16GB) |
| Storage | 50GB SSD | 100GB NVMe |

### 5.3 API Specification
Base URL: `https://{host}:8000/api/v1/`

**Authentication**: API Key in header `X-API-Key`

**Endpoints**:
- `POST /chat` - Main conversation
- `POST /intent` - Intent classification
- `POST /keywords` - Keyword suggestions
- `POST /escalate` - Human handoff
- `POST /webhook/doubletick` - WhatsApp webhook
- `POST /admin/ingest` - Data ingestion
- `GET /health` - Health check

---

## 6. Knowledge Base Schema

### 6.1 Entity Schema
```json
{
  "entity_type": "string",
  "name": "string",
  "attributes": {},
  "metadata": {
    "last_updated": "date",
    "version": "string"
  }
}
```

### 6.2 Script Schema
```json
{
  "script_id": "string",
  "intent": "string",
  "triggers": ["string"],
  "response_template": "string",
  "keywords": ["string"],
  "escalation_threshold": "number"
}
```

### 6.3 Intent Schema
```json
{
  "intent_id": "string",
  "keywords": ["string"],
  "suggested_responses": ["string"],
  "confidence_boost": "number"
}
```

---

## 7. User Flows

### 7.1 Bot Creator: Keyword Lookup
1. Bot creator describes user goal in natural language
2. System queries RAG for relevant scripts/intents
3. System returns suggested keywords + sample scripts
4. Bot creator selects appropriate keyword

### 7.2 End User: WhatsApp Conversation
1. User sends message via WhatsApp
2. Double Tick forwards to agent webhook
3. Agent classifies intent, retrieves context
4. Agent generates response using vLLM
5. Response sent back via Double Tick API
6. If escalation needed, route to human

### 7.3 Admin: Knowledge Update
1. Admin uploads new data (CSV/JSON/PDF)
2. System validates and parses data
3. System generates embeddings
4. System indexes in ChromaDB
5. New knowledge available immediately

---

## 8. Milestones

### Phase 1: Foundation
- Project structure setup
- FastAPI skeleton
- Basic health endpoint

### Phase 2: RAG Pipeline
- ChromaDB integration
- Embedding generation
- Context retrieval

### Phase 3: Knowledge Base
- Schema definitions
- Data loader/parser
- Initial data population

### Phase 4: Agent Core
- Intent classifier
- Response engine + vLLM
- Escalation manager

### Phase 5: API Endpoints
- All REST endpoints
- Authentication
- Rate limiting

### Phase 6: Integration
- Double Tick webhook
- End-to-end testing
- Performance tuning

### Phase 7: DevOps
- Docker setup
- GitHub Actions
- Deployment automation

---

## 9. Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| GPU unavailability | High | Support CPU fallback with smaller model |
| Double Tick API changes | Medium | Abstract integration layer |
| Poor intent accuracy | High | Iterative tuning of RAG parameters |
| Knowledge base scaling | Medium | Consider Qdrant if ChromaDB limits hit |

---

## 10. Appendix

### A. Glossary
- **RAG**: Retrieval Augmented Generation
- **vLLM**: High-throughput LLM serving engine
- **Intent**: User's underlying goal/purpose
- **Double Tick**: WhatsApp Business API provider

### B. References
- vLLM Documentation: https://docs.vllm.ai
- ChromaDB Docs: https://docs.trychroma.com
- FastAPI Docs: https://fastapi.tiangolo.com
- Double Tick API: https://doubletick.io/docs
