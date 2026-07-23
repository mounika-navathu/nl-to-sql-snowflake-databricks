import time
from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

from src.snowflake_engine import SnowflakeEngine
from src.databricks_rag import DatabricksRAGRetriever
from src.sql_generator import SnowflakeSQLGenerator
from src.sql_guardrails import SQLGuardrailValidator

app = FastAPI(
    title="NL-to-SQL Assistant over Snowflake (RAG + Databricks)",
    description="Enterprise API leveraging Databricks for RAG schema indexing and Snowflake for analytical query execution.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize engines
snowflake_engine = SnowflakeEngine()
databricks_rag = DatabricksRAGRetriever()
sql_generator = SnowflakeSQLGenerator()
guardrails = SQLGuardrailValidator(max_limit=1000)

# Initial schema index sync on startup
schema_metadata = snowflake_engine.extract_schema_metadata()
databricks_rag.index_snowflake_schema(schema_metadata)


class QueryRequest(BaseModel):
    query: str = Field(..., example="Show top 5 enterprise customers by total revenue spent in 2024")
    execute_on_snowflake: bool = Field(True, description="Whether to execute generated SQL on Snowflake DW")


class QueryResponse(BaseModel):
    natural_language_query: str
    generated_sql: str
    is_safe: bool
    guardrail_status: str
    explanation: str
    retrieved_tables: List[str]
    execution_result: Optional[Dict[str, Any]] = None
    pipeline_latency_ms: float


@app.get("/")
def read_root():
    return {
        "system": "NL-to-SQL Assistant over Snowflake (RAG + Databricks)",
        "status": "online",
        "mode": "Simulated (Mock)" if snowflake_engine.use_mock else "Live Cloud",
        "documentation": "/docs"
    }


@app.post("/api/v1/query", response_model=QueryResponse)
def process_natural_language_query(req: QueryRequest):
    start_time = time.time()
    
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="Query prompt cannot be empty.")

    # Step 1: Databricks Schema RAG Retrieval
    retrieved_schemas = databricks_rag.retrieve_relevant_schema(req.query, top_k=3)
    retrieved_table_names = [s["table_name"] for s in retrieved_schemas]

    # Step 2: Generate Snowflake SQL
    generated_sql, explanation = sql_generator.generate_sql(req.query, retrieved_schemas)

    # Step 3: Security & Guardrail Check
    is_safe, guardrail_reason, sanitized_sql = guardrails.validate_sql(generated_sql)

    execution_result = None
    if is_safe and req.execute_on_snowflake:
        # Step 4: Execute on Snowflake
        execution_result = snowflake_engine.execute_query(sanitized_sql)

    total_latency_ms = round((time.time() - start_time) * 1000, 2)

    return QueryResponse(
        natural_language_query=req.query,
        generated_sql=sanitized_sql,
        is_safe=is_safe,
        guardrail_status=guardrail_reason,
        explanation=explanation,
        retrieved_tables=retrieved_table_names,
        execution_result=execution_result,
        pipeline_latency_ms=total_latency_ms
    )


@app.post("/api/v1/schema/sync")
def sync_schema_metadata():
    """Extracts Snowflake metadata and re-indexes Databricks vector store."""
    metadata = snowflake_engine.extract_schema_metadata()
    res = databricks_rag.index_snowflake_schema(metadata)
    return {
        "status": "success",
        "synced_tables": list(metadata.keys()),
        "rag_response": res
    }
