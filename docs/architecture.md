
# RAG_Shield — System Architecture

## 1. Architecture Overview

RAG_Shield is a locally hosted, multi-tenant Retrieval-Augmented
Generation (RAG) system with Role-Based Access Control (RBAC).

The system retrieves authorized document chunks before passing
context to a local Large Language Model (LLM).

## 2. System Architecture

```mermaid
flowchart TD
    U["Users: Admin / HR / Employee"]
    F["Streamlit Frontend"]
    A["FastAPI Backend"]
    S["Authentication and Rate Limiting"]
    DB[("SQLite Database")]
    P["Prompt Injection Guard"]
    E["Sentence Transformer"]
    Q[("Qdrant Vector Database")]
    R["Tenant and Role Filter"]
    C["Authorized Document Chunks"]
    B["RAG Prompt Builder"]
    L["Ollama - Llama 3.2"]
    O["Answer and Sources"]

    U --> F
    F -->|HTTP REST API| A
    A --> S
    S <-->|User Verification| DB
    S -->|Authenticated Question| P
    P --> E
    E -->|384-dimensional Vector| R
    S -->|Tenant ID and Role| R
    R --> Q
    Q --> C
    C --> B
    B --> L
    L --> O
    O --> A
    A --> F
    A -->|Audit Events| DB
```

## 3. Document Ingestion Pipeline

```mermaid
flowchart TD
    PDF["PDF Document"]
    LOAD["PDF Text Extraction"]
    CLEAN["Text Cleaning"]
    SPLIT["Text Chunking"]
    EMB["Embedding Generation"]
    META["Attach Security Metadata"]
    STORE[("Qdrant Vector Database")]

    PDF --> LOAD
    LOAD --> CLEAN
    CLEAN --> SPLIT
    SPLIT --> EMB
    EMB --> META
    META --> STORE
```

Each stored document chunk contains:

- Text content
- Embedding vector
- Tenant ID
- Document ID
- Allowed roles

## 4. Security Architecture

The system implements the following security mechanisms:

- HTTP Basic Authentication
- Salted PBKDF2 password hashing
- Tenant-level document isolation
- Role-Based Access Control
- Pattern-based prompt injection detection
- Request rate limiting
- Tenant-scoped audit logging

Document authorization is enforced during vector retrieval,
before document context is passed to the LLM.

## 5. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Backend | FastAPI |
| Vector Database | Qdrant |
| Relational Database | SQLite |
| Embeddings | Sentence Transformers |
| LLM Runtime | Ollama |
| Language Model | Llama 3.2 3B |
| Automated Testing | Pytest |
| Code Quality | Ruff |
| Version Control | Git and GitHub |

## 6. Deployment Architecture

RAG_Shield runs locally without requiring paid cloud services
or external LLM APIs.

- Frontend: localhost:8501
- Backend: localhost:8000
- SQLite: Local database storage
- Qdrant: Local vector storage
- Ollama: Local LLM inference

The current implementation is designed for local demonstration
and development rather than production-scale deployment.
