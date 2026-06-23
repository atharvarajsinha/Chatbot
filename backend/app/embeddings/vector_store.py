import chromadb
from chromadb.utils.embedding_functions import (
    OpenAIEmbeddingFunction,
    SentenceTransformerEmbeddingFunction,
)

from app.core.config import get_settings
from app.database.schema_scanner import SchemaDocument


class SchemaVectorStore:
    def __init__(self) -> None:
        settings = get_settings()
        self.client = chromadb.PersistentClient(path=settings.chroma_persist_dir)

        if settings.embedding_provider == "openai" and settings.openai_api_key:
            embedding_fn = OpenAIEmbeddingFunction(
                api_key=settings.openai_api_key,
                model_name=settings.openai_embedding_model,
            )
        else:
            embedding_fn = SentenceTransformerEmbeddingFunction(
                model_name="all-MiniLM-L6-v2"
            )

        self.collection = self.client.get_or_create_collection(
            "oracle_schema",
            embedding_function=embedding_fn,
        )

    def upsert_schema(self, docs: list[SchemaDocument]) -> int:
        if not docs:
            return 0

        self.collection.upsert(
            ids=[document.id for document in docs],
            documents=[document.content for document in docs],
            metadatas=[document.metadata for document in docs],
        )
        return len(docs)

    def search(self, question: str, k: int = 8) -> list[dict]:
        result = self.collection.query(query_texts=[question], n_results=k)
        documents = result.get("documents", [[]])[0]
        ids = result.get("ids", [[]])[0]
        distances = (
            result.get("distances", [[]])[0]
            if result.get("distances")
            else [None] * len(documents)
        )

        return [
            {
                "source": ids[index],
                "content": documents[index],
                "score": distances[index],
            }
            for index in range(len(documents))
        ]
