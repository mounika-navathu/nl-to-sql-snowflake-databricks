import sys
import os
import time
import pandas as pd
import plotly.express as px
import streamlit as st

# Add parent directory to python path for imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.snowflake_engine import SnowflakeEngine
from src.databricks_rag import DatabricksRAGRetriever
from src.sql_generator import SnowflakeSQLGenerator
from src.sql_guardrails import SQLGuardrailValidator

# Page Configuration
st.set_page_config(
    page_title="NL-to-SQL Assistant | Snowflake + Databricks",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (Dark Mode Modern Glassmorphism Aesthetic)
st.markdown("""
<style>
    /* Dark Theme Custom Colors */
    .stApp {
        background-color: #0b0f19;
        color: #e2e8f0;
    }
    
    /* Header Styling */
    .main-header {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 24px;
        margin-bottom: 24px;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.5);
    }
    .header-title {
        font-size: 28px;
        font-weight: 700;
        background: linear-gradient(90deg, #38bdf8 0%, #818cf8 50%, #c084fc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 8px;
    }
    .header-subtitle {
        color: #94a3b8;
        font-size: 15px;
    }
    
    /* Badges */
    .badge-databricks {
        background-color: #ff360022;
        color: #ff5e36;
        border: 1px solid #ff360044;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }
    .badge-snowflake {
        background-color: #29b5e822;
        color: #29b5e8;
        border: 1px solid #29b5e844;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }
    
    /* Metric Cards */
    .metric-card {
        background: #1e293b;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 16px;
        text-align: center;
    }
    .metric-val {
        font-size: 22px;
        font-weight: 700;
        color: #38bdf8;
    }
    .metric-lbl {
        font-size: 12px;
        color: #94a3b8;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_pipeline_components():
    sf_engine = SnowflakeEngine()
    rag_retriever = DatabricksRAGRetriever()
    sql_gen = SnowflakeSQLGenerator()
    guard = SQLGuardrailValidator(max_limit=500)
    
    # Initialize index
    metadata = sf_engine.extract_schema_metadata()
    rag_retriever.index_snowflake_schema(metadata)
    
    return sf_engine, rag_retriever, sql_gen, guard

snowflake_engine, databricks_rag, sql_generator, guardrails = load_pipeline_components()

# Session State for Query History
if "history" not in st.session_state:
    st.session_state.history = []

# Sidebar Navigation & Settings
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/f/ff/Snowflake_Logo.svg", width=160)
    st.markdown("### ⚡ System Status")
    
    mode_label = "Simulated / Local Mock" if snowflake_engine.use_mock else "Live Cloud Active"
    st.info(f"**Execution Mode:**\n{mode_label}")
    
    st.markdown("---")
    st.markdown("### 🔍 Sample Query Library")
    
    sample_queries = [
        "Show top 5 enterprise customers by total revenue spent in 2024",
        "Which marketing campaigns had the highest spend and budget utilization?",
        "List active products sorted by lowest inventory stock",
        "Give me total orders, revenue, and average order value grouped by status"
    ]
    
    selected_sample = None
    for q in sample_queries:
        if st.button(q, use_container_width=True):
            selected_sample = q
            
    st.markdown("---")
    st.markdown("### 🛠 Architecture Specs")
    st.markdown("""
    - **Schema Store:** Databricks Vector Search / FAISS
    - **Target Warehouse:** Snowflake DW
    - **Security:** Guardrail AST Validator
    - **Dialect:** Snowflake SQL (`QUALIFY`, `ILIKE`)
    """)

# Main Header Component
st.markdown("""
<div class="main-header">
    <div style="display: flex; justify-content: space-between; align-items: center;">
        <div>
            <div class="header-title">NL-to-SQL Assistant over Snowflake</div>
            <div class="header-subtitle">Databricks RAG Schema Indexing + Snowflake Query Execution & Analytics</div>
        </div>
        <div>
            <span class="badge-databricks">Databricks Vector Search</span>
            <span class="badge-snowflake">Snowflake DW</span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Main Application Tabs
tab_studio, tab_rag, tab_history = st.tabs(["💬 NL Query Studio", "🧠 Databricks RAG Explorer", "📜 Execution Logs"])

# ==================== TAB 1: NL QUERY STUDIO ====================
with tab_studio:
    default_prompt = selected_sample if selected_sample else "Show top 5 enterprise customers by total revenue spent in 2024"
    
    user_query = st.text_area(
        "Enter your question in natural language:",
        value=default_prompt,
        height=90,
        placeholder="e.g. What were the top selling product categories last month?"
    )

    col_btn, col_chk, _ = st.columns([2, 3, 5])
    with col_btn:
        run_query_btn = st.button("🚀 Generate & Execute SQL", type="primary", use_container_width=True)
    with col_chk:
        auto_execute = st.checkbox("Execute query on Snowflake DW", value=True)

    if run_query_btn and user_query.strip():
        with st.spinner("Databricks RAG indexing schema context & synthesizing Snowflake SQL..."):
            start_total = time.time()
            
            # Step 1: Databricks Vector Retrieval
            t0 = time.time()
            retrieved_schemas = databricks_rag.retrieve_relevant_schema(user_query, top_k=3)
            t_rag = round((time.time() - t0) * 1000, 2)
            
            # Step 2: LLM SQL Synthesis
            t1 = time.time()
            generated_sql, explanation = sql_generator.generate_sql(user_query, retrieved_schemas)
            t_sql = round((time.time() - t1) * 1000, 2)
            
            # Step 3: Guardrail Security Check
            is_safe, guardrail_reason, sanitized_sql = guardrails.validate_sql(generated_sql)
            
            # Step 4: Snowflake DW Execution
            t_dw = 0.0
            exec_result = None
            if is_safe and auto_execute:
                t2 = time.time()
                exec_result = snowflake_engine.execute_query(sanitized_sql)
                t_dw = exec_result.get("execution_time_ms", 0.0)

            total_ms = round((time.time() - start_total) * 1000, 2)

            # Store in History Log
            st.session_state.history.append({
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "query": user_query,
                "sql": sanitized_sql,
                "status": "Success" if is_safe else "Blocked",
                "latency_ms": total_ms
            })

        # Display Latency Metrics Row
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.markdown(f'<div class="metric-card"><div class="metric-val">{t_rag} ms</div><div class="metric-lbl">Databricks RAG Retrieval</div></div>', unsafe_allow_html=True)
        with m2:
            st.markdown(f'<div class="metric-card"><div class="metric-val">{t_sql} ms</div><div class="metric-lbl">LLM SQL Generation</div></div>', unsafe_allow_html=True)
        with m3:
            st.markdown(f'<div class="metric-card"><div class="metric-val">{t_dw} ms</div><div class="metric-lbl">Snowflake DW Execution</div></div>', unsafe_allow_html=True)
        with m4:
            st.markdown(f'<div class="metric-card"><div class="metric-val">{total_ms} ms</div><div class="metric-lbl">End-to-End Pipeline</div></div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Security Status Alert
        if is_safe:
            st.success(f"✅ **Guardrail Passed:** {guardrail_reason}")
        else:
            st.error(f"🚨 **Guardrail Violation:** {guardrail_reason}")

        # SQL Code Section
        st.markdown("### 📝 Generated Snowflake SQL")
        st.code(sanitized_sql, language="sql")
        st.caption(f"💡 Explanation: {explanation}")

        # Execution Results & Visualizations
        if exec_result and exec_result.get("success"):
            st.markdown("---")
            st.markdown("### 📊 Query Execution Results")
            
            df = exec_result["dataframe"]
            
            col_df, col_chart = st.columns([1, 1])
            with col_df:
                st.dataframe(df, use_container_width=True)
                st.caption(f"Rows returned: {len(df)} | Bytes scanned: {exec_result.get('bytes_scanned', 0):,} bytes | Warehouse: {exec_result.get('warehouse_used')}")
                
            with col_chart:
                numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
                str_cols = df.select_dtypes(include=['object', 'string']).columns.tolist()
                
                if len(numeric_cols) > 0 and len(str_cols) > 0:
                    fig = px.bar(
                        df, 
                        x=str_cols[0], 
                        y=numeric_cols[0], 
                        color=str_cols[0],
                        title=f"{numeric_cols[0]} by {str_cols[0]}",
                        template="plotly_dark"
                    )
                    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
                    st.plotly_chart(fig, use_container_width=True)
                elif len(numeric_cols) >= 2:
                    fig = px.line(df, y=numeric_cols[0], title=f"{numeric_cols[0]} Trend", template="plotly_dark")
                    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("Results displayed in table format above.")

        # RAG Context Expander
        with st.expander("🔍 View Databricks RAG Schema Context Retrieved"):
            for idx, doc in enumerate(retrieved_schemas, 1):
                st.markdown(f"**{idx}. Table: `{doc['table_name']}`** (Similarity Score: `{doc['similarity_score']}`)")
                st.markdown(f"*{doc.get('description', '')}*")
                st.code(doc.get("ddl", ""), language="sql")

# ==================== TAB 2: DATABRICKS RAG EXPLORER ====================
with tab_rag:
    st.markdown("### 🧠 Databricks Vector Store & Schema Index")
    st.markdown("Databricks extracts DDLs and metadata from Snowflake DW, creates embeddings, and performs semantic similarity retrieval to supply context to the LLM.")
    
    col_search, col_test = st.columns([1, 1])
    
    with col_search:
        st.markdown("#### 📖 Indexed Table Catalog")
        all_metadata = snowflake_engine.extract_schema_metadata()
        for t_name, t_meta in all_metadata.items():
            with st.expander(f"📌 Table: {t_name}"):
                st.markdown(f"**Description:** {t_meta.get('description', '')}")
                st.markdown("**Columns:**")
                cols_df = pd.DataFrame(t_meta.get("columns", []), columns=["Column Name", "Data Type", "Description"])
                st.table(cols_df)
                st.markdown("**DDL:**")
                st.code(t_meta.get("ddl", ""), language="sql")
                
    with col_test:
        st.markdown("#### ⚡ Live Vector Search Tester")
        test_query = st.text_input("Enter query to test semantic table retrieval:", value="customer spending and order amounts")
        if test_query:
            results = databricks_rag.retrieve_relevant_schema(test_query, top_k=5)
            for r in results:
                st.markdown(f"**Table:** `{r['table_name']}` | **Similarity Score:** `{r['similarity_score']}`")
                st.markdown(f"*{r.get('description', '')}*")
                st.markdown("---")

# ==================== TAB 3: EXECUTION LOGS ====================
with tab_history:
    st.markdown("### 📜 Audit Log & Query Execution History")
    if st.session_state.history:
        history_df = pd.DataFrame(st.session_state.history)
        st.dataframe(history_df, use_container_width=True)
    else:
        st.info("No queries executed in this session yet. Run queries from the 'NL Query Studio' tab.")
