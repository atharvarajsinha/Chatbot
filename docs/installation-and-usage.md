# RAG Oracle Chatbot Installation and Usage Guide

This guide explains how to install all prerequisites, configure the backend, run the frontend, synchronize Oracle schema metadata, and ask questions through the chatbot.

## 1. Prerequisites

| Tool | Why it is needed | Recommended version |
| --- | --- | --- |
| Docker Desktop / Docker Engine | Runs backend and frontend containers | Latest stable |
| Docker Compose | Starts the full local stack | Compose v2 |
| Python | Local backend development | 3.12+ |
| Node.js and npm | Local frontend development | Node 20+ or 22+ |
| Oracle Database | Source database queried by the chatbot | 19c, 21c, 23ai, or compatible |
| Oracle read-only user | Prevents write operations at the database account level | Custom analytics user |
| OpenAI API key | Required when `LLM_PROVIDER=openai` | Active API key |

## 2. Install Docker

### Windows

1. Download Docker Desktop from <https://www.docker.com/products/docker-desktop/>.
2. Run the installer.
3. Enable WSL 2 integration when prompted.
4. Restart the computer if Docker requests it.
5. Open Docker Desktop and wait until it shows **Docker is running**.
6. Verify the installation in PowerShell:

   ```powershell
   docker --version
   docker compose version
   ```

### macOS

1. Download Docker Desktop for your chip type, Apple Silicon or Intel, from <https://www.docker.com/products/docker-desktop/>.
2. Open the `.dmg` file and drag Docker into **Applications**.
3. Start Docker Desktop.
4. Verify the installation:

   ```bash
   docker --version
   docker compose version
   ```

### Linux Ubuntu/Debian

1. Update package metadata:

   ```bash
   sudo apt-get update
   ```

2. Install Docker dependencies:

   ```bash
   sudo apt-get install -y ca-certificates curl gnupg
   ```

3. Add Docker's official GPG key and repository by following the latest Docker documentation for your distribution: <https://docs.docker.com/engine/install/>.
4. Install Docker Engine and Compose plugin:

   ```bash
   sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
   ```

5. Optional: allow your user to run Docker without `sudo`:

   ```bash
   sudo usermod -aG docker "$USER"
   ```

6. Log out and back in, then verify:

   ```bash
   docker --version
   docker compose version
   ```

## 3. Configure Oracle Database Access

Create or choose a read-only Oracle user. The application also validates SQL, but the database account should still enforce least privilege.

Example Oracle grants:

```sql
CREATE USER analytics_reader IDENTIFIED BY "change-me";
GRANT CREATE SESSION TO analytics_reader;
GRANT SELECT ON hr.employees TO analytics_reader;
GRANT SELECT ON hr.departments TO analytics_reader;
```

For production, grant only the schemas, tables, or views that the chatbot is allowed to read.

## 4. Configure Backend Environment

1. Copy the sample environment file:

   ```bash
   cp backend/.env.example backend/.env
   ```

2. Edit `backend/.env`:

   ```env
   JWT_SECRET_KEY=replace-with-a-long-random-secret
   ORACLE_DSN=hostname:1521/service_name
   ORACLE_USER=analytics_reader
   ORACLE_PASSWORD=change-me
   LLM_PROVIDER=openai
   OPENAI_API_KEY=sk-your-key
   OPENAI_MODEL=gpt-4o-mini
   EMBEDDING_PROVIDER=sentence-transformers
   CHROMA_PERSIST_DIR=../vector_store/chroma
   ```

3. Use `LLM_PROVIDER=mock` only for smoke testing. It returns a static Oracle `SELECT ... FROM dual` response and does not generate real SQL.

## 5. Run with Docker Compose

From the repository root:

```bash
docker compose up --build
```

Services:

| Service | URL | Purpose |
| --- | --- | --- |
| Backend API | <http://localhost:8000> | FastAPI service |
| API docs | <http://localhost:8000/docs> | Swagger/OpenAPI documentation |
| Frontend | <http://localhost:5173> | React dashboard |

Stop the stack:

```bash
docker compose down
```

## 6. Run Locally Without Docker

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

On Windows PowerShell, activate the virtual environment with:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Frontend

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Then open <http://localhost:5173>.

## 7. Synchronize Schema Metadata

The chatbot must index Oracle metadata before it can generate grounded SQL.

1. Get a token:

   ```bash
   TOKEN=$(curl -s -X POST "http://localhost:8000/api/v1/auth/login?username=demo&password=demo" | python -c "import json,sys; print(json.load(sys.stdin)['access_token'])")
   ```

2. Scan Oracle metadata and write embeddings into ChromaDB:

   ```bash
   curl -X POST "http://localhost:8000/api/v1/schema/sync" \
     -H "Authorization: Bearer $TOKEN"
   ```

3. A successful response looks like:

   ```json
   {
     "indexed_documents": 128
   }
   ```

## 8. Ask a Question

Use the frontend chat window or call the API directly:

```bash
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"question":"What is the average salary by department?"}'
```

The response includes:

1. User question
2. Retrieved schema context
3. Generated Oracle SQL
4. Query result rows
5. Business insight
6. Visualization recommendation
7. Query execution time

## 9. Recommended Production Deployment Checklist

- Replace the demo login with your identity provider or enterprise SSO.
- Store secrets in Kubernetes Secrets, AWS Secrets Manager, Azure Key Vault, or OCI Vault.
- Use a dedicated Oracle read-only user with strict grants.
- Restrict CORS origins in `backend/app/main.py` to trusted domains.
- Configure TLS at the ingress or load balancer.
- Persist `vector_store/chroma` on durable storage.
- Add observability for prompt, retrieval, SQL validation, execution time, and database errors.
- Run automated tests and frontend builds in CI before deployment.

## 10. Troubleshooting

| Problem | Fix |
| --- | --- |
| `DPI-1047` or Oracle client error | Use `oracledb` thin mode connection string or install Oracle Instant Client if your environment requires thick mode. |
| `Invalid token` | Log in again and pass the returned bearer token. |
| No schema context retrieved | Run `/api/v1/schema/sync` and confirm Oracle grants are correct. |
| Generated SQL references wrong tables | Add table/column comments, business definitions, or documentation into the vector index. |
| Docker cannot connect to Oracle on localhost | Use `host.docker.internal` on Docker Desktop, or the network-reachable database hostname. |
