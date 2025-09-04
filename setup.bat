@echo off
echo Setting up Agentic Brilliance...

REM Check for Node.js
where node >nul 2>nul
if %errorlevel% neq 0 (
    echo ERROR: Node.js is not installed
    echo Please install Node.js from https://nodejs.org
    pause
    exit /b 1
) else (
    echo OK: Node.js is installed
)

REM Check for Python
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed
    echo Please install Python from https://python.org
    pause
    exit /b 1
) else (
    echo OK: Python is installed
)

REM Setup backend
echo.
echo Setting up backend...
cd backend

REM Create virtual environment
python -m venv venv
call venv\Scripts\activate

REM Install dependencies
pip install -r requirements.txt

REM Create .env file if it doesn't exist
if not exist .env (
    echo Creating .env file...
    (
        echo # Pinecone Configuration
        echo PINECONE_API_KEY=your-pinecone-api-key
        echo PINECONE_ENVIRONMENT=your-pinecone-environment
        echo PINECONE_INDEX_NAME=agentic-brilliance
        echo.
        echo # Ollama Configuration
        echo OLLAMA_BASE_URL=http://localhost:11434
        echo OLLAMA_MODEL=llama2
        echo.
        echo # LangSmith Configuration  
        echo LANGSMITH_API_KEY=your-langsmith-api-key
        echo LANGSMITH_PROJECT=agentic-brilliance
        echo.
        echo # MCP Configuration
        echo MCP_ENABLED=true
        echo.
        echo # Server Configuration
        echo HOST=0.0.0.0
        echo PORT=8000
        echo DEBUG=true
    ) > .env
    echo .env file created
    echo IMPORTANT: Please update .env with your API keys
)

REM Create uploads directory
if not exist uploads mkdir uploads

cd ..

REM Setup frontend
echo.
echo Setting up frontend...
cd frontend
call npm install

cd ..

REM Check for Ollama
echo.
echo Checking Ollama...
where ollama >nul 2>nul
if %errorlevel% neq 0 (
    echo WARNING: Ollama is not installed
    echo Please install Ollama from https://ollama.ai
) else (
    echo OK: Ollama is installed
    echo Pulling llama2 model (this may take a while^)...
    ollama pull llama2
)

echo.
echo Setup complete!
echo.
echo Next steps:
echo 1. Update backend\.env with your API keys
echo 2. Install Ollama if not already installed
echo 3. Run the application:
echo    - Backend: cd backend ^&^& python main.py
echo    - Frontend: cd frontend ^&^& npm run dev
echo    - Or use Docker: docker-compose up --build
echo.
echo Access the application at http://localhost:3000
pause