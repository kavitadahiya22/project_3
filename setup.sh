#!/bin/bash
# Installation script for Penetration Testing API

echo "🚀 Setting up Penetration Testing API with CrewAI Agents"
echo "=================================================="

# Check if Python is installed
if ! command -v python &> /dev/null; then
    echo "❌ Python is not installed. Please install Python 3.11 or higher."
    exit 1
fi

# Check Python version
python_version=$(python --version 2>&1 | awk '{print $2}')
echo "✅ Python version: $python_version"

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

# Check if Docker is installed
if command -v docker &> /dev/null; then
    echo "✅ Docker is available"
    
    # Check if Docker Compose is available
    if command -v docker-compose &> /dev/null || docker compose version &> /dev/null; then
        echo "✅ Docker Compose is available"
        echo "🐳 You can start services with: docker-compose up -d"
    else
        echo "⚠️ Docker Compose is not available"
    fi
else
    echo "⚠️ Docker is not installed. Install Docker for containerized deployment."
fi

# Check if Ollama is installed
if command -v ollama &> /dev/null; then
    echo "✅ Ollama is available"
    echo "🤖 Pull DeepSeek model with: ollama pull deepseek-coder"
else
    echo "⚠️ Ollama is not installed."
    echo "📥 Install from: https://ollama.ai/download"
    echo "🤖 After installation, run: ollama pull deepseek-coder"
fi

# Create environment file
if [ ! -f .env ]; then
    echo "⚙️ Creating environment file..."
    cp .env.example .env
    echo "✅ Environment file created. Please review and update .env file."
else
    echo "✅ Environment file already exists"
fi

# Create reports directory
mkdir -p reports
echo "✅ Reports directory created"

echo ""
echo "🎉 Setup completed!"
echo ""
echo "Next steps:"
echo "1. Review and update the .env file with your configuration"
echo "2. Start MongoDB: docker-compose up -d mongodb"
echo "3. Start Ollama: ollama serve (or docker-compose up -d ollama)"
echo "4. Pull DeepSeek model: ollama pull deepseek-coder"
echo "5. Start the API: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
echo ""
echo "API will be available at: http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
echo ""
echo "For Docker deployment: docker-compose up -d"
