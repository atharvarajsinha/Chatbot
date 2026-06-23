from langchain_openai import ChatOpenAI

from app.core.config import get_settings

SYSTEM_PROMPT = """
You generate safe Oracle SQL for analytics.
Use only retrieved schema context.
Return SQL only.
Generate a single read-only SELECT or WITH query.
Never use DML, DDL, comments, PL/SQL, or semicolons.
""".strip()


class SQLGenerator:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.llm = None

        if self.settings.llm_provider == "openai" and self.settings.openai_api_key:
            self.llm = ChatOpenAI(
                model=self.settings.openai_model,
                api_key=self.settings.openai_api_key,
                temperature=0,
            )

    def generate(
        self,
        question: str,
        context: list[dict],
        history: list[dict] | None = None,
    ) -> str:
        if self.llm is None:
            return (
                "SELECT 'Configure LLM_PROVIDER=openai to generate live Oracle SQL' "
                "AS message FROM dual"
            )

        schema_context = "\n".join(item["content"] for item in context)
        prompt = (
            f"Schema context:\n{schema_context}\n"
            f"Conversation history: {history or []}\n"
            f"Question: {question}"
        )
        response = self.llm.invoke(
            [
                ("system", SYSTEM_PROMPT),
                ("human", prompt),
            ]
        )

        return response.content.strip().strip("`").removeprefix("sql").strip()
