from pydantic import BaseModel, Field
from typing import Any

class ChatRequest(BaseModel):
    question: str = Field(..., min_length=2)
    conversation_id: str | None = None

class RetrievedContext(BaseModel):
    source: str
    content: str
    score: float | None = None

class VisualizationRecommendation(BaseModel):
    type: str
    title: str
    x_axis: str | None = None
    y_axis: str | None = None
    reason: str

class ChatResponse(BaseModel):
    conversation_id: str
    user_question: str
    retrieved_schema_context: list[RetrievedContext]
    generated_oracle_sql: str
    query_result: list[dict[str, Any]]
    business_insight: str
    visualization_recommendation: VisualizationRecommendation
    execution_time_ms: float
