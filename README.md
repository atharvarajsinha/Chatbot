# RAG Oracle Chatbot

A production-ready Retrieval-Augmented Generation (RAG) chatbot for Oracle Database analytics. The application scans Oracle schema metadata, embeds it into a vector store, retrieves relevant schema context for each question, generates safe Oracle SQL, executes read-only queries, and returns business insights with visualization recommendations.

## What It Does

- Converts natural-language business questions into Oracle-compatible SQL.
- Grounds SQL generation with retrieved table, column, and business metadata.
- Blocks destructive SQL and allows only read-only `SELECT`/`WITH` queries.
- Executes row-limited Oracle queries through a dedicated backend service.
- Maintains conversation memory for follow-up questions.
- Displays generated SQL, retrieved context, result rows, insights, and charts in a modern dashboard.

## Repository Layout

```text
rag-oracle-chatbot/
├── frontend/                 # React + TypeScript + Recharts dashboard
├── backend/                  # FastAPI backend
│   ├── app/api/              # REST endpoints
│   ├── app/core/             # Settings/configuration
│   ├── app/database/         # Oracle connection and schema scanner
│   ├── app/embeddings/       # Chroma vector store integration
│   ├── app/llm/              # LLM SQL generation
│   ├── app/security/         # JWT auth and SQL validator
│   ├── app/services/         # RAG orchestration service
│   └── app/schemas/          # Pydantic API models
├── vector_store/             # Local persistent Chroma data
├── docs/                     # Architecture and installation guides
├── tests/                    # Unit tests
├── k8s/                      # Kubernetes manifests
├── Dockerfile                # Backend image
├── docker-compose.yml        # Local full-stack runtime
└── README.md
```

## Architecture

```text
User Question
      ↓
Retrieve Relevant Schema Context from ChromaDB
      ↓
LLM Generates Oracle SQL
      ↓
SQL Validator Allows Read-Only SELECT/WITH Only
      ↓
Oracle Query Execution
      ↓
Business Insight and Visualization Recommendation
      ↓
Dashboard/API Response
```

## Quick Start

For step-by-step setup, Docker installation instructions, Oracle configuration, schema sync, and usage examples, read:

**[Installation and Usage Guide](docs/installation-and-usage.md)**

If Docker is already installed and configured:

```bash
cp backend/.env.example backend/.env
# Edit backend/.env with Oracle and LLM settings.
docker compose up --build
```

Open:

- Frontend: <http://localhost:5173>
- Backend API: <http://localhost:8000>
- API docs: <http://localhost:8000/docs>

## Core API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/api/v1/auth/login` | Returns a JWT access token. |
| `POST` | `/api/v1/schema/sync` | Scans Oracle metadata and updates vector embeddings. |
| `POST` | `/api/v1/chat` | Answers a natural-language database question. |
| `GET` | `/api/v1/history` | Returns in-memory conversation history. |
| `GET` | `/health` | Health check endpoint. |

## Example Question

```text
What is the average salary by department?
```

Example generated SQL:

```sql
SELECT
    d.department_name,
    AVG(e.salary) AS avg_salary
FROM employees e
JOIN departments d
    ON e.department_id = d.department_id
GROUP BY d.department_name
ORDER BY avg_salary DESC
```

The response includes retrieved schema context, generated SQL, result rows, an insight summary, a chart recommendation, and execution timing.

## Security Model

The project uses layered protections:

1. JWT authentication for API access.
2. A dedicated Oracle read-only user is recommended.
3. SQL validation blocks DML, DDL, PL/SQL, comments, and multi-statement payloads.
4. Query execution wraps generated SQL with a maximum row limit.
5. Retrieved schema context constrains SQL generation to known metadata.

## Development Checks

```bash
python -m py_compile $(find backend/app -name '*.py')
cd frontend && npm run lint
```
