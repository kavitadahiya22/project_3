@echo off
REM Installation script for Penetration Testing API (Windows)

echo 🚀 Setting up Penetration Testing API with CrewAI Agents
echo ==================================================

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed. Please install Python 3.11 or higher.
    pause
    exit /b 1
)

REM Display Python version
echo ✅ Python is available
python --version

REM Install Python dependencies
echo 📦 Installing Python dependencies...
pip install -r requirements.txt

REM Check if Docker is installed
docker --version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Docker is available
    
    REM Check if Docker Compose is available
    docker-compose --version >nul 2>&1
    if %errorlevel% equ 0 (
        echo ✅ Docker Compose is available
        echo 🐳 You can start services with: docker-compose up -d
    ) else (
        docker compose version >nul 2>&1
        if %errorlevel% equ 0 (
            echo ✅ Docker Compose is available
            echo 🐳 You can start services with: docker compose up -d
        ) else (
            echo ⚠️ Docker Compose is not available
        )
    )
) else (
    echo ⚠️ Docker is not installed. Install Docker for containerized deployment.
)

REM Check if Ollama is installed
ollama --version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Ollama is available
    echo 🤖 Pull DeepSeek model with: ollama pull deepseek-coder
) else (
    echo ⚠️ Ollama is not installed.
    echo 📥 Install from: https://ollama.ai/download/windows
    echo 🤖 After installation, run: ollama pull deepseek-coder
)

REM Create environment file
if not exist .env (
    echo ⚙️ Creating environment file...
    copy .env.example .env
    echo ✅ Environment file created. Please review and update .env file.
) else (
    echo ✅ Environment file already exists
)

REM Create reports directory
if not exist reports mkdir reports
echo ✅ Reports directory created

echo.
echo 🎉 Setup completed!
echo.
echo Next steps:
echo 1. Review and update the .env file with your configuration
echo 2. Start MongoDB: docker-compose up -d mongodb
echo 3. Start Ollama: ollama serve (or docker-compose up -d ollama)
echo 4. Pull DeepSeek model: ollama pull deepseek-coder
echo 5. Start the API: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
echo.
echo API will be available at: http://localhost:8000
echo API Documentation: http://localhost:8000/docs
echo.
echo For Docker deployment: docker-compose up -d
echo.
pause
