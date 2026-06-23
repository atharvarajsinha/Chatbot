import time
from typing import Any
import oracledb
from app.core.config import get_settings

class OracleClient:
    def __init__(self) -> None:
        self.settings = get_settings()

    def connection(self):
        return oracledb.connect(user=self.settings.oracle_user, password=self.settings.oracle_password, dsn=self.settings.oracle_dsn)

    def execute_read_only(self, sql: str) -> tuple[list[dict[str, Any]], float]:
        started = time.perf_counter()
        limited_sql = f"SELECT * FROM ({sql}) WHERE ROWNUM <= {self.settings.max_query_rows}"
        with self.connection() as conn:
            with conn.cursor() as cur:
                cur.execute(limited_sql)
                columns = [d[0].lower() for d in cur.description or []]
                rows = [dict(zip(columns, row)) for row in cur.fetchall()]
        return rows, (time.perf_counter() - started) * 1000
