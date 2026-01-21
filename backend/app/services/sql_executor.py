import re
from sqlalchemy import create_engine, text
from app.core.config import settings

class SQLExecutor:
    def __init__(self):
        # Target DB connection (Read-Only enforcement relies on user rights + parsing)
        self.engine = create_engine(settings.TARGET_DATABASE_URL)

    def is_safe_read_only(self, sql: str) -> bool:
        """
        Basic regex check to ensure SQL is read-only.
        Deny: INSERT, UPDATE, DELETE, DROP, ALTER, GRANT, TRUNCATE, CREATE
        Allow: SELECT, WITH, SHOW, DESCRIBE
        """
        unsafe_patterns = [
            r"\bINSERT\b", r"\bUPDATE\b", r"\bDELETE\b", r"\bDROP\b", 
            r"\bALTER\b", r"\bGRANT\b", r"\bTRUNCATE\b", r"\bCREATE\b",
            r"\bEXEC\b"
        ]
        upper_sql = sql.upper()
        for pattern in unsafe_patterns:
            if re.search(pattern, upper_sql):
                return False
        return True

    def execute_query(self, sql: str, timeout: int = None):
        if not self.is_safe_read_only(sql):
            raise ValueError("Unsafe SQL detected: Only read-only queries are allowed.")
        
        timeout = timeout or settings.DEFAULT_TIMEOUT
        
        # In a real scenario, use execution_options(timeout=timeout) if driver supports
        # For this demo, we assume the query is safe and run it.
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(sql))
                keys = result.keys()
                data = [dict(zip(keys, row)) for row in result]
                return data
        except Exception as e:
            return {"error": str(e)}
