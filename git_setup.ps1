# PowerShell Script to Initialize Git and Connect with GitHub Repository

Write-Host "==========================================================================" -ForegroundColor Cyan
Write-Host "  NL-to-SQL Assistant over Snowflake (RAG + Databricks) - GitHub Setup" -ForegroundColor Cyan
Write-Host "==========================================================================" -ForegroundColor Cyan

# 1. Initialize Git Repository
if (-not (Test-Path ".git")) {
    Write-Host "[1/4] Initializing Git repository..." -ForegroundColor Yellow
    git init
    git branch -M main
} else {
    Write-Host "[1/4] Git repository already initialized." -ForegroundColor Green
}

# 2. Stage All Files
Write-Host "[2/4] Staging files..." -ForegroundColor Yellow
git add .

# 3. Create Initial Commit
Write-Host "[3/4] Creating initial commit..." -ForegroundColor Yellow
git commit -m "feat: Initial commit of NL-to-SQL Assistant over Snowflake with Databricks RAG architecture"

Write-Host "--------------------------------------------------------------------------" -ForegroundColor Gray
Write-Host "SUCCESS: Local git repository ready!" -ForegroundColor Green
Write-Host "--------------------------------------------------------------------------" -ForegroundColor Gray
Write-Host "Next Steps to Connect to your GitHub Repository:" -ForegroundColor White
Write-Host " 1. Create a new repository on GitHub (e.g., 'nl-to-sql-snowflake-databricks')" -ForegroundColor White
Write-Host " 2. Run the following commands in your terminal:" -ForegroundColor White
Write-Host "    git remote add origin https://github.com/YOUR_GITHUB_USERNAME/nl-to-sql-snowflake-databricks.git" -ForegroundColor Yellow
Write-Host "    git push -u origin main" -ForegroundColor Yellow
Write-Host "==========================================================================" -ForegroundColor Cyan
