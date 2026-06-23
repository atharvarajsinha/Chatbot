from fastapi import APIRouter, Depends
from app.database.schema_scanner import OracleSchemaScanner
from app.embeddings.vector_store import SchemaVectorStore
from app.schemas.chat import ChatRequest, ChatResponse
from app.security.auth import create_access_token, require_user
from app.services.chat_service import ChatService, _MEMORY

router = APIRouter(prefix="/api/v1")

@router.post("/auth/login")
def login(username: str, password: str):
    return {"access_token": create_access_token(username), "token_type": "bearer"}

@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, user: str = Depends(require_user)):
    return ChatService().ask(payload.question, payload.conversation_id)

@router.post("/schema/sync")
def sync_schema(user: str = Depends(require_user)):
    docs = OracleSchemaScanner().scan()
    count = SchemaVectorStore().upsert_schema(docs)
    return {"indexed_documents": count}

@router.get("/history")
def history(user: str = Depends(require_user)):
    return _MEMORY
