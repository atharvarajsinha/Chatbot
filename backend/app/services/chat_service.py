from uuid import uuid4

from app.database.oracle import OracleClient
from app.embeddings.vector_store import SchemaVectorStore
from app.llm.sql_generator import SQLGenerator
from app.schemas.chat import (
    ChatResponse,
    RetrievedContext,
    VisualizationRecommendation,
)
from app.security.sql_validator import validate_read_only_oracle_sql

_MEMORY: dict[str, list[dict]] = {}


class ChatService:
    def __init__(self) -> None:
        self.vectors = SchemaVectorStore()
        self.sql_generator = SQLGenerator()
        self.oracle = OracleClient()

    def ask(self, question: str, conversation_id: str | None = None) -> ChatResponse:
        cid = conversation_id or str(uuid4())
        history = _MEMORY.setdefault(cid, [])
        context = self.vectors.search(question)
        generated_sql = self.sql_generator.generate(question, context, history)
        sql = validate_read_only_oracle_sql(generated_sql)
        rows, elapsed = self.oracle.execute_read_only(sql)
        insight = self._insight(question, rows)
        visualization = self._visualization(rows)

        history.append(
            {
                "question": question,
                "sql": sql,
                "rows_preview": rows[:5],
                "insight": insight,
            }
        )

        return ChatResponse(
            conversation_id=cid,
            user_question=question,
            retrieved_schema_context=[RetrievedContext(**item) for item in context],
            generated_oracle_sql=sql,
            query_result=rows,
            business_insight=insight,
            visualization_recommendation=visualization,
            execution_time_ms=elapsed,
        )

    def _insight(self, question: str, rows: list[dict]) -> str:
        if not rows:
            return (
                "No rows matched the question. Consider broadening filters or "
                "syncing schema metadata."
            )

        return (
            f"The query returned {len(rows)} row(s) for: {question}. "
            "Review the highest or lowest values in the result table for "
            "business drivers."
        )

    def _visualization(self, rows: list[dict]) -> VisualizationRecommendation:
        if rows and len(rows[0]) >= 2:
            keys = list(rows[0].keys())
            return VisualizationRecommendation(
                type="bar",
                title="Result comparison",
                x_axis=keys[0],
                y_axis=keys[1],
                reason=(
                    "Categorical result with a numeric measure is best shown as "
                    "a bar chart."
                ),
            )

        return VisualizationRecommendation(
            type="kpi",
            title="Key metric",
            reason="Single-value or compact output is best shown as a KPI card.",
        )
