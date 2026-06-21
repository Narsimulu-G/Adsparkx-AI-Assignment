@echo off
echo ========================================================
echo   CloudScale Persona-Adaptive Support Agent Setup
echo ========================================================
echo.

:: Check Python installation
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in your PATH.
    echo Please install Python 3.11 or higher.
    exit /b 1
)

:: Install Dependencies
echo [INFO] Installing required libraries from requirements.txt...
python -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Dependency installation failed.
    exit /b 1
)
echo [SUCCESS] Dependencies installed.
echo.

:: Generate Sample Documents
echo [INFO] Generating support documents (Markdown and PDF)...
python scripts/generate_sample_data.py
if %errorlevel% neq 0 (
    echo [ERROR] Sample data generation failed.
    exit /b 1
)
echo [SUCCESS] Articles created under /data.
echo.

:: Index Documents in FAISS
echo [INFO] Vectorizing documents and creating FAISS index...
python -m src.ingestion
if %errorlevel% neq 0 (
    echo [ERROR] Database indexing failed.
    exit /b 1
)
echo [SUCCESS] Vector store initialized in /vector_db.
echo.

:: Route based on arguments
if "%1"=="--test" (
    echo [INFO] Launching automated scenario tests...
    python -m tests.test_agent --test
    exit /b 0
)

if "%1"=="--cli" (
    echo [INFO] Starting interactive CLI Chatbot...
    python -m tests.test_agent
    exit /b 0
)

echo [INFO] Launching Streamlit Web Application Dashboard...
streamlit run src/app.py


:end
