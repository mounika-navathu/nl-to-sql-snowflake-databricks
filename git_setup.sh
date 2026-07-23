#!/bin/bash
# Shell Script to Initialize Git and Connect with GitHub Repository

echo "=========================================================================="
echo "  NL-to-SQL Assistant over Snowflake (RAG + Databricks) - GitHub Setup"
echo "=========================================================================="

if [ ! -d ".git" ]; then
    echo "[1/4] Initializing Git repository..."
    git init
    git branch -M main
else
    echo "[1/4] Git repository already initialized."
fi

echo "[2/4] Staging files..."
git add .

echo "[3/4] Creating initial commit..."
git commit -m "feat: Initial commit of NL-to-SQL Assistant over Snowflake with Databricks RAG architecture"

echo "--------------------------------------------------------------------------"
echo "SUCCESS: Local git repository ready!"
echo "--------------------------------------------------------------------------"
echo "Next Steps to Connect to your GitHub Repository:"
echo " 1. Create a new repository on GitHub (e.g., 'nl-to-sql-snowflake-databricks')"
echo " 2. Run the following commands in your terminal:"
echo "    git remote add origin https://github.com/YOUR_GITHUB_USERNAME/nl-to-sql-snowflake-databricks.git"
echo "    git push -u origin main"
echo "=========================================================================="
