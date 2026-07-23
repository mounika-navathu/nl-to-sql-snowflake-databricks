import re
from typing import Dict, Any, Tuple

FORBIDDEN_KEYWORDS = [
    r"\bDROP\b", r"\bDELETE\b", r"\bUPDATE\b", r"\bINSERT\b", 
    r"\bALTER\b", r"\bTRUNCATE\b", r"\bGRANT\b", r"\bREVOKE\b", 
    r"\bCREATE\b", r"\bMERGE\b", r"\bEXEC\b", r"\bEXECUTE\b"
]

class SQLGuardrailValidator:
    """
    Enterprise Guardrail Engine for SQL security & query safety.
    Ensures zero destructive operations, prevents SQL injections, 
    and enforces safety constraints (e.g., maximum row limits).
    """

    def __init__(self, max_limit: int = 1000):
        self.max_limit = max_limit

    def validate_sql(self, sql_query: str) -> Tuple[bool, str, str]:
        """
        Validates SQL query safety.
        Returns: (is_safe: bool, reason: str, sanitized_sql: str)
        """
        cleaned_sql = sql_query.strip()
        
        # Remove trailing semicolon if present
        if cleaned_sql.endswith(";"):
            cleaned_sql = cleaned_sql[:-1].strip()

        # 1. Multi-statement injection check
        if ";" in cleaned_sql:
            return False, "Multi-statement queries detected. Only single SELECT queries are permitted.", cleaned_sql

        # 2. Must start with SELECT or WITH (CTE)
        sql_upper = cleaned_sql.upper()
        if not (sql_upper.startswith("SELECT") or sql_upper.startswith("WITH")):
            return False, "Query must be a read-only SELECT statement or WITH clause.", cleaned_sql

        # 3. Check for forbidden DDL / DML operations
        for pattern in FORBIDDEN_KEYWORDS:
            if re.search(pattern, sql_upper):
                forbidden_word = pattern.replace(r"\b", "")
                return False, f"Destructive or modifying operation detected ({forbidden_word}). Query rejected.", cleaned_sql

        # 4. Inject automatic LIMIT if missing or exceeds threshold
        sanitized_sql = self._enforce_limit(cleaned_sql)

        return True, "Query passed all security guardrails.", sanitized_sql

    def _enforce_limit(self, sql: str) -> str:
        """Injects or bounds the LIMIT clause on SELECT statements."""
        sql_upper = sql.upper()
        match = re.search(r"\bLIMIT\s+(\d+)", sql_upper)
        
        if match:
            current_limit = int(match.group(1))
            if current_limit > self.max_limit:
                # Replace with max limit
                sql = re.sub(r"\bLIMIT\s+\d+", f"LIMIT {self.max_limit}", sql, flags=re.IGNORECASE)
        else:
            # Append limit at end of query
            sql = f"{sql} LIMIT {self.max_limit}"

        return sql
