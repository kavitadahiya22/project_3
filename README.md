# Penetration Testing API with CrewAI Agents

A comprehensive FastAPI application that provides penetration testing capabilities using CrewAI agents, Ollama DeepSeek model, MongoDB for data storage, and PDF report generation.

## Features

- **FastAPI REST API** with `/invoke-pentest` endpoint
- **Modular CrewAI Agents** for different penetration testing tasks
- **Ollama DeepSeek Model** integration for AI-powered analysis
- **MongoDB** for storing scan data and reports
- **PDF Report Generation** with detailed findings
- **Docker Containerization** for easy deployment

## Project Structure

```
project_3/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py              # Configuration settings
│   ├── models/                # Pydantic models
│   │   ├── __init__.py
│   │   ├── pentest.py
│   │   └── report.py
│   ├── database/              # MongoDB connection and operations
│   │   ├── __init__.py
│   │   ├── connection.py
│   │   └── operations.py
│   ├── agents/                # CrewAI agents
│   │   ├── __init__.py
│   │   ├── base_agent.py
│   │   ├── network_scanner.py
│   │   ├── vulnerability_scanner.py
│   │   └── report_generator.py
│   ├── services/              # Business logic services
│   │   ├── __init__.py
│   │   ├── pentest_service.py
│   │   ├── pdf_service.py
│   │   └── ollama_service.py
│   └── utils/                 # Utility functions
│       ├── __init__.py
│       └── helpers.py
├── docker/
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── init-mongo.js
├── tests/
│   ├── __init__.py
│   ├── test_api.py
│   └── test_agents.py
├── reports/                   # Generated PDF reports
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

1. **Clone and setup the project:**
   ```bash
   cd "c:\Users\KavitaDeshwal\Documents\work doc\project_3"
   pip install -r requirements.txt
   ```

2. **Install and run Ollama with DeepSeek model:**
   ```bash
   # Install Ollama (Windows)
   # Download from https://ollama.ai/download/windows
   
   # Pull DeepSeek model
   ollama pull deepseek-coder
   ```

3. **Setup MongoDB with Docker:**
   ```bash
   docker-compose up -d mongodb
   ```

4. **Setup environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

## Usage

1. **Start the FastAPI server:**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

2. **Invoke penetration test:**
   ```bash
   curl -X POST "http://localhost:8000/invoke-pentest" \
        -H "Content-Type: application/json" \
        -d '{"target": "192.168.1.1", "scan_type": "comprehensive"}'
   ```

3. **Access API documentation:**
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## API Endpoints

- `POST /invoke-pentest` - Start a penetration test
- `GET /reports/{report_id}` - Get report details
- `GET /reports/{report_id}/pdf` - Download PDF report
- `GET /status/{task_id}` - Check task status

## Docker Deployment

```bash
docker-compose up -d
```

This will start:
- FastAPI application
- MongoDB database
- Ollama service

## Development

Run tests:
```bash
pytest tests/
```

## License

MIT License
