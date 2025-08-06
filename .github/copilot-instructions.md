<!-- Use this file to provide workspace-specific custom instructions to Copilot. For more details, visit https://code.visualstudio.com/docs/copilot/copilot-customization#_use-a-githubcopilotinstructionsmd-file -->

# Penetration Testing API with CrewAI Agents

This is a comprehensive FastAPI application that provides penetration testing capabilities using CrewAI agents, Ollama DeepSeek model integration, MongoDB for data storage, and PDF report generation.

## Project Structure and Architecture

### Key Components:
- **FastAPI Application** (`app/main.py`): REST API with endpoints for penetration testing
- **CrewAI Agents** (`app/agents/`): Modular AI agents for different testing phases
- **MongoDB Integration** (`app/database/`): Document storage for reports and scan data
- **Ollama Service** (`app/services/ollama_service.py`): AI analysis using DeepSeek model
- **PDF Generation** (`app/services/pdf_service.py`): Comprehensive report generation
- **Docker Configuration** (`docker/`): Containerized deployment setup

### Agent Architecture:
1. **NetworkScannerAgent**: Port scanning and service detection
2. **VulnerabilityScannerAgent**: Security vulnerability assessment
3. **ReportGeneratorAgent**: Comprehensive report compilation

### API Endpoints:
- `POST /invoke-pentest`: Start penetration test
- `GET /status/{task_id}`: Check task progress  
- `GET /reports/{report_id}`: Retrieve report details
- `GET /reports/{report_id}/pdf`: Download PDF report
- `GET /health`: Health check

## Development Guidelines

### Code Style:
- Follow PEP 8 for Python code formatting
- Use type hints for all function parameters and return values
- Implement comprehensive error handling with try-catch blocks
- Add detailed docstrings for all classes and methods
- Use async/await for I/O operations

### Security Considerations:
- Validate all user inputs, especially target addresses
- Implement rate limiting for API endpoints
- Use environment variables for sensitive configuration
- Log security events and audit trails
- Follow ethical hacking principles

### Testing:
- Write unit tests for all agent classes
- Include integration tests for API endpoints
- Mock external dependencies (Ollama, MongoDB) in tests
- Test error handling and edge cases
- Verify security boundaries

### Dependencies Management:
- Keep requirements.txt updated with exact versions
- Use virtual environments for development
- Test compatibility with Docker containers
- Monitor security vulnerabilities in dependencies

## AI Agent Best Practices

### CrewAI Implementation:
- Define clear roles and goals for each agent
- Use appropriate tools for each agent's function
- Implement proper task delegation and coordination
- Handle agent failures gracefully
- Log agent activities for debugging

### Ollama Integration:
- Check model availability before use
- Implement fallback responses when AI is unavailable
- Use appropriate prompts for security analysis
- Handle API timeouts and connection errors
- Cache AI responses when appropriate

## Database Schema

### Collections:
- **reports**: Main penetration test reports
- **vulnerabilities**: Individual vulnerability findings
- **scan_results**: Network scan data

### Indexes:
- reports: report_id (unique), target, generated_at
- vulnerabilities: report_id, severity, type
- scan_results: report_id, target, scan_timestamp

## Deployment Notes

### Docker Services:
- FastAPI application (port 8000)
- MongoDB database (port 27017)
- Ollama AI service (port 11434)
- Optional Mongo Express (port 8081)

### Environment Variables:
- Configure MongoDB connection strings
- Set Ollama model and endpoints
- Define logging levels and file paths
- Configure security keys and tokens

## Contributing

When working on this project:
1. Test all changes with Docker Compose
2. Verify AI model integration works correctly
3. Ensure database migrations are backward compatible
4. Update documentation for API changes
5. Run security scans on code changes
