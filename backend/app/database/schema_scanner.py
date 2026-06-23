from dataclasses import dataclass
from app.database.oracle import OracleClient

@dataclass
class SchemaDocument:
    id: str
    content: str
    metadata: dict

class OracleSchemaScanner:
    def __init__(self, client: OracleClient | None = None) -> None:
        self.client = client or OracleClient()

    def scan(self) -> list[SchemaDocument]:
        query = """
        SELECT c.owner, c.table_name, c.column_name, c.data_type, c.nullable,
               cc.comments AS column_comment, tc.comments AS table_comment
        FROM all_tab_columns c
        LEFT JOIN all_col_comments cc ON cc.owner=c.owner AND cc.table_name=c.table_name AND cc.column_name=c.column_name
        LEFT JOIN all_tab_comments tc ON tc.owner=c.owner AND tc.table_name=c.table_name
        WHERE c.owner = USER
        ORDER BY c.table_name, c.column_id
        """
        rows, _ = self.client.execute_read_only(query)
        docs: list[SchemaDocument] = []
        for row in rows:
            content = (
                f"Table {row['table_name']} column {row['column_name']} type {row['data_type']} "
                f"nullable {row['nullable']}. Table description: {row.get('table_comment') or 'n/a'}. "
                f"Column description: {row.get('column_comment') or 'n/a'}."
            )
            docs.append(SchemaDocument(id=f"{row['owner']}.{row['table_name']}.{row['column_name']}", content=content, metadata=row))
        return docs
