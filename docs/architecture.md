# Database and RAG Architecture

1. `OracleSchemaScanner` reads `ALL_TAB_COLUMNS`, comments, and owner-scoped metadata.
2. `SchemaVectorStore` embeds each metadata document into ChromaDB.
3. Chat requests retrieve the most relevant schema chunks for the user prompt.
4. `SQLGenerator` prompts the LLM to produce only Oracle read-only SQL.
5. `validate_read_only_oracle_sql` blocks DDL, DML, comments, multiple statements, and non-SELECT roots.
6. `OracleClient` executes a row-limited wrapper query and returns dictionaries for API/UI rendering.
7. `ChatService` builds insights, visualization recommendations, and conversation memory.
