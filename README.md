
# 🛡️ RAG_Shield

### Permission-Aware Multi-Tenant RAG System

![Python](https://img.shields.io/badge/Python-3.13-blue)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688)
![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-red)
![Qdrant](https://img.shields.io/badge/VectorDB-Qdrant-purple)
![Tests](https://img.shields.io/badge/Tests-63%20Passed-brightgreen)
![Coverage](https://img.shields.io/badge/Coverage-83%25-brightgreen)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 📌 Overview

RAG_Shield is a locally hosted, multi-tenant Retrieval-Augmented Generation (RAG) system designed for permission-aware enterprise knowledge retrieval.

It enables users to ask questions about organizational documents while enforcing tenant isolation and Role-Based Access Control (RBAC).

Authorization is enforced during document retrieval, before sensitive context reaches the language model. The system operates locally without paid cloud services or external LLM APIs.

## ✨ Key Features

- **Multi-Tenant Isolation:** Separates documents belonging to different organizations.
- **Role-Based Access Control:** Supports Admin, HR and Employee roles.
- **RAG-Based Question Answering:** Generates answers from authorized document context.
- **Local LLM:** Uses Ollama with Llama 3.2 3B.
- **Authentication:** Salted PBKDF2 password hashing and HTTP Basic Authentication.
- **Prompt Injection Detection:** Blocks known suspicious instruction patterns.
- **Rate Limiting:** Restricts excessive API requests.
- **Audit Logging:** Records application and security events.
- **Interactive Dashboard:** Streamlit chat interface with admin audit logs.
- **Source Attribution:** Provides document sources with generated answers.

## 🏗️ System Architecture

```mermaid
flowchart TD
    U["Users: Admin / HR / Employee"]
    F["Streamlit Frontend"]
    A["FastAPI Backend"]
    S["Authentication and Rate Limiting"]
    DB[("SQLite")]
    P["Prompt Guard"]
    E["Embedding Model"]
    Q[("Qdrant: Tenant and Role Filtering")]
    B["RAG Prompt Builder"]
    L["Ollama - Local LLM"]
    O["Answer and Sources"]

    U --> F
    F --> A
    A --> S
    S <--> DB
    S --> P
    P --> E
    E --> Q
    S -->|Tenant ID and Role| Q
    Q -->|Authorized Context| B
    P -->|Question| B
    B --> L
    L --> O
    O --> A
    A --> F
    A -->|Audit Logs| DB
```

For detailed architecture and document ingestion workflow, see [Architecture Documentation](docs/architecture.md).

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Backend | FastAPI |
| Frontend | Streamlit |
| Vector Database | Qdrant |
| Relational Database | SQLite |
| Embeddings | Sentence Transformers |
| Local LLM | Ollama / Llama 3.2 3B |
| Testing | Pytest |
| Code Quality | Ruff |

## 🔐 Role-Based Access Control

Example document permissions:

| Document | Admin | HR | Employee |
|---|---|---|---|
| General Policies | Yes | Yes | Yes |
| Leave Policies | Yes | Yes | Yes |
| Restricted HR Documents | Yes | Yes | No |
| Confidential Financial Reports | Yes | No | No |

Document access depends on the authenticated user's tenant and assigned document permissions.

## 📂 Project Structure

```text
RAG_Shield/
├── app/
│   ├── main.py
│   ├── config.py
│   └── services/
├── frontend/
│   └── dashboard.py
├── scripts/
├── tests/
│   └── automated/
├── docs/
│   └── architecture.md
├── data/
├── requirements.txt
├── requirements-dev.txt
├── pytest.ini
├── ruff.toml
├── LICENSE
└── README.md
```

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.13
- Git
- Ollama

### 1. Clone the repository

```bash
git clone https://github.com/ayushrawat637/RAG_Shield.git
cd RAG_Shield
```

### 2. Create and activate a virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Download the local LLM

Install Ollama from https://ollama.com/download and run:

```bash
ollama pull llama3.2:3b
```


### 5. Initialize databases and demonstration data

```bash
python -m app.services.database
python -m scripts.setup_demo_data
```

Configure demonstration user passwords when prompted.

The setup script automatically creates the vector collection and ingests five fictional documents with tenant-specific and role-based permissions.

Repeated execution skips existing demonstration documents.


### 6. Start the backend

```bash
uvicorn app.main:app --reload --reload-dir app
```

API documentation: http://127.0.0.1:8000/docs

### 7. Start the frontend

Open another terminal, activate the virtual environment and run:

```bash
python -m streamlit run frontend/dashboard.py
```

Application: http://localhost:8501

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Application information |
| GET | /health | Health check |
| GET | /me | Current user profile |
| POST | /search | Authorized document retrieval |
| POST | /ask | RAG-based question answering |
| GET | /audit-logs | Admin-only audit logs |

## 🧪 Automated Testing

| Metric | Result |
|---|---|
| Total Tests | 63 |
| Passed | 63 |
| Failed | 0 |
| Pass Rate | 100% |
| Backend Statement Coverage | 83% |

Tests cover authentication, password security, tenant isolation, RBAC, prompt injection detection, rate limiting, audit logging and API integration.

```bash
pip install -r requirements-dev.txt
python -m pytest
```

Generate a coverage report:

```bash
python -m pytest --cov=app --cov-report=term-missing --cov-report=html
```

API tests use isolated databases and mocked AI generation.

## 📸 Screenshots

### Login Page
![Login Page](docs/screenshots/login.png)

### Authorized Admin Access
![Admin Access](docs/screenshots/admin_access.png)

### Role-Based Access Control
![RBAC](docs/screenshots/rbac.png)

### Tenant Isolation
![Tenant Isolation](docs/screenshots/tenant_isolation.png)

### Audit Logs Dashboard
![Audit Logs](docs/screenshots/audit_logs.png)

### Automated Test Coverage
![Test Coverage](docs/screenshots/test_coverage.png)


## 🚧 Limitations and Future Improvements

The current implementation is intended for local development and demonstration. Prompt injection detection is pattern-based, and rate limiting uses in-memory storage.

Planned improvements:

- JWT-based authentication
- Administrative document upload
- OCR support for scanned PDFs
- Docker deployment
- Distributed rate limiting
- Advanced prompt injection detection
- GitHub Actions CI/CD

## 📜 License

Licensed under the [MIT License](LICENSE).

---

**RAG_Shield — Permission-Aware Knowledge Retrieval**
