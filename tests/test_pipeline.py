import unittest
import os
import sys

# Ensure project root is in sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.snowflake_engine import SnowflakeEngine
from src.databricks_rag import DatabricksRAGRetriever
from src.sql_generator import SnowflakeSQLGenerator
from src.sql_guardrails import SQLGuardrailValidator


class TestNLToSQLPipeline(unittest.TestCase):

    def test_snowflake_schema_extraction(self):
        engine = SnowflakeEngine()
        metadata = engine.extract_schema_metadata()
        self.assertIsInstance(metadata, dict)
        self.assertIn("CUSTOMERS", metadata)
        self.assertIn("ORDERS", metadata)
        self.assertIn("ddl", metadata["CUSTOMERS"])

    def test_snowflake_query_execution(self):
        engine = SnowflakeEngine()
        result = engine.execute_query("SELECT * FROM CUSTOMERS LIMIT 5;")
        self.assertTrue(result["success"])
        self.assertGreater(result["row_count"], 0)
        self.assertIn("execution_time_ms", result)
        self.assertIsInstance(result["data"], list)

    def test_databricks_rag_indexing_and_retrieval(self):
        engine = SnowflakeEngine()
        metadata = engine.extract_schema_metadata()
        
        rag = DatabricksRAGRetriever()
        index_res = rag.index_snowflake_schema(metadata)
        self.assertEqual(index_res["status"], "success")
        
        retrieved = rag.retrieve_relevant_schema("show total customer spend", top_k=2)
        self.assertGreater(len(retrieved), 0)
        table_names = [r["table_name"] for r in retrieved]
        self.assertTrue("CUSTOMERS" in table_names or "ORDERS" in table_names)
        self.assertIn("similarity_score", retrieved[0])

    def test_sql_guardrails_safety(self):
        guard = SQLGuardrailValidator(max_limit=500)
        
        # 1. Valid Read-Only SELECT Query
        valid_sql = "SELECT * FROM CUSTOMERS WHERE COUNTRY = 'USA';"
        is_safe, reason, sanitized = guard.validate_sql(valid_sql)
        self.assertTrue(is_safe)
        self.assertIn("LIMIT 500", sanitized)
        
        # 2. Destructive DROP TABLE Query (Blocked)
        destructive_sql = "DROP TABLE CUSTOMERS;"
        is_safe, reason, sanitized = guard.validate_sql(destructive_sql)
        self.assertFalse(is_safe)

        # 3. Multi-statement SQL Injection (Blocked)
        injection_sql = "SELECT * FROM ORDERS; DROP TABLE USERS;"
        is_safe, reason, sanitized = guard.validate_sql(injection_sql)
        self.assertFalse(is_safe)
        self.assertIn("Multi-statement", reason)

    def test_sql_generator(self):
        generator = SnowflakeSQLGenerator()
        dummy_schemas = [{
            "table_name": "CUSTOMERS",
            "description": "Customer demographics",
            "ddl": "CREATE TABLE CUSTOMERS (CUSTOMER_ID VARCHAR, FIRST_NAME VARCHAR);"
        }]
        
        sql, exp = generator.generate_sql("show top customers", dummy_schemas)
        self.assertIn("SELECT", sql.upper())
        self.assertGreater(len(exp), 0)

    def test_fastapi_app_import(self):
        try:
            from app.main import app
            self.assertEqual(app.title, "NL-to-SQL Assistant over Snowflake (RAG + Databricks)")
        except ImportError:
            self.skipTest("FastAPI not installed in current environment; will run when dependencies are installed via pip.")


if __name__ == "__main__":
    unittest.main()
