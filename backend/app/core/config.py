from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "RAG Oracle Chatbot"
    environment: str = "development"
    jwt_secret_key: str = "change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    oracle_dsn: str = "localhost:1521/FREEPDB1"
    oracle_user: str = "analytics_reader"
    oracle_password: str = "change-me"
    llm_provider: str = "mock"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    embedding_provider: str = "sentence-transformers"
    openai_embedding_model: str = "text-embedding-3-small"
    chroma_persist_dir: str = "../vector_store/chroma"
    max_query_rows: int = 500
    sql_timeout_seconds: int = 30
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

@lru_cache
def get_settings() -> Settings:
    return Settings()
