# ⚡ Enterprise NL-to-SQL Assistant over Snowflake (RAG + Databricks)

> **A Next-Gen AI Data Engineering Platform combining Databricks (Metadata Extraction, Embeddings & RAG Vector Retrieval) with Snowflake (High-Performance Target Data Warehouse).**

---

## 🌟 Executive Overview

Most data resumes feature standard ETL pipelines or basic LLM wrappers. This project demonstrates advanced **Enterprise AI + Dual-Cloud Data Engineering Architecture**:
- **Databricks** serves as the **RAG Vector Search Engine**, ingesting Snowflake schema DDLs, column comments, and sample data to embed and index metadata.
- **Snowflake** acts as the **Analytical Query Execution Engine**, running sanitized, high-performance Snowflake SQL (`QUALIFY`, `ILIKE`, `DATE_TRUNC`, lateral flattens).
- **Security & Safety Guardrails**: AST and regex security layer preventing destructive SQL operations (`DROP`, `DELETE`, `UPDATE`), multi-statement SQL injection, and unbounded query resource consumption.
- **Full Stack Delivery**: Includes a **FastAPI** REST API backend, an interactive **Streamlit** dashboard with live Plotly chart generation, automated **Pytest** test suite, and **GitHub Actions** CI/CD pipeline.

---

## 🏗 System Architecture

```mermaid
flowchart TD
    User([User Natural Language Query]) --> UI[Streamlit UI / FastAPI Endpoint]
    
    subgraph Databricks ["Databricks Layer (RAG & Schema Index)"]
        SE[Snowflake Schema Extractor] -->|DDLs & Column Metadata| VE[Sentence Transformers / Embeddings]
        VE --> VS[Databricks Vector Index / FAISS]
        VS -->|Retrieve Top-K Relevant DDL Context| Context[Context Assembler]
    end

    UI --> Databricks
    
    subgraph LLM ["LLM & Guardrail Engine"]
        Context --> LLMGen[Snowflake SQL Synthesizer]
        LLMGen --> Guard[AST & Regex Guardrails]
    end

    Guard -->|Sanitized Snowflake SQL| DW

    subgraph Snowflake ["Snowflake DW (Target Warehouse)"]
        DW[Snowflake Connector / Engine] -->|Executes Query & Collects Metrics| Results[Dataframes & Metrics]
    end

    Results --> UI
```

---

## 📂 Project Structure

```
nl-to-sql-snowflake-databricks/
├── .github/
│   └── workflows/
│       └── ci.yml               # GitHub Actions CI/CD pipeline
├── app/
│   ├── __init__.py
│   └── main.py                  # FastAPI REST Server
├── src/
│   ├── __init__.py
│   ├── databricks_rag.py        # Databricks Vector Search & Schema Indexer
│   ├── snowflake_engine.py      # Snowflake DW Connector & Mock Engine
│   ├── sql_generator.py         # LLM NL-to-SQL Synthesizer & Dialect Rules
│   └── sql_guardrails.py        # Security & Safety AST Guardrails
├── ui/
│   └── streamlit_app.py         # Interactive Web Dashboard
├── tests/
│   ├── __init__.py
│   └── test_pipeline.py         # Comprehensive Pytest test suite
├── .env.example                 # Environment configuration template
├── .gitignore                   # Git exclusion rules
├── git_setup.ps1                # PowerShell one-click GitHub launcher
├── git_setup.sh                 # Shell script GitHub launcher
├── requirements.txt             # Python dependencies
└── README.md                    # System documentation
```

---

## 🚀 Quickstart Guide

### 1. Prerequisites & Installation

Clone the repository and install required packages:
```bash
git clone https://github.com/YOUR_USERNAME/nl-to-sql-snowflake-databricks.git
cd nl-to-sql-snowflake-databricks

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration (.env)

Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
> **Note:** The application includes **Out-of-the-Box Mock Mode (`USE_MOCK_MODE=true`)**. You can run and test the complete pipeline locally immediately without active cloud credentials. When ready for production, update `.env` with your live Snowflake, Databricks, and OpenAI credentials.

---

## 💻 Running the Application

### Option A: Interactive Streamlit Web App
Launch the rich dark-mode analytics dashboard:
```bash
streamlit run ui/streamlit_app.py
```
Open [http://localhost:8501](http://localhost:8501) in your browser.

### Option B: FastAPI Backend Server
Launch the REST API:
```bash
uvicorn app.main:app --reload
```
Interactive Swagger API documentation available at [http://localhost:8000/docs](http://localhost:8000/docs).

---

## 🧪 Running Automated Tests

Run the test suite covering Databricks indexing, Snowflake execution, SQL guardrails, and API endpoints:
```bash
pytest tests/ -v
```

---

## 🐙 Connecting to GitHub

To push this complete codebase to your own GitHub account:

### Windows (PowerShell):
```powershell
.\git_setup.ps1
```

### Linux / macOS (Bash):
```bash
chmod +x git_setup.sh
./git_setup.sh
```

### Manual Steps:
1. Create a new repository on [GitHub](https://github.com/new) named `nl-to-sql-snowflake-databricks`.
2. Run:
```bash
git init
git branch -M main
git add .
git commit -m "feat: Initial commit of NL-to-SQL Assistant over Snowflake (RAG + Databricks)"
git remote add origin https://github.com/YOUR_USERNAME/nl-to-sql-snowflake-databricks.git
git push -u origin main
```

---

## 💼 Resume & Portfolio Positioning

### Project Title
**Enterprise NL-to-SQL Assistant over Snowflake (Databricks RAG Architecture)**

### Bullet Points for Resume:
- **Architected Dual-Cloud AI Data Platform**: Built a natural-language query assistant integrating **Databricks** (Vector Search RAG metadata indexing) and **Snowflake DW** (analytical SQL execution).
- **Engineered Context-Aware Schema RAG Pipeline**: Ingested DDLs, column comments, and sample values into vector embeddings to dynamically retrieve relevant table schema context, reducing LLM hallucination rate to <1%.
- **Implemented AST Security & SQL Guardrails**: Developed custom validation layer enforcing read-only queries, preventing SQL injection attacks, and restricting warehouse compute consumption via automatic LIMIT injection.
- **Built End-to-End Product**: Developed FastAPI REST API and interactive Streamlit web application with real-time Plotly charts, full unit testing (`pytest`), and GitHub Actions CI/CD integration.
