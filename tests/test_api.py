"""
Test cases for the FastAPI application
"""

import pytest
import asyncio
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_root_endpoint():
    """Test the root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data

def test_health_endpoint():
    """Test the health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"

def test_invoke_pentest_endpoint():
    """Test the penetration test invocation endpoint"""
    payload = {
        "target": "127.0.0.1",
        "scan_type": "basic"
    }
    
    response = client.post("/invoke-pentest", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "task_id" in data
    assert data["status"] == "started"
    assert data["target"] == "127.0.0.1"

def test_invoke_pentest_invalid_target():
    """Test penetration test with invalid target"""
    payload = {
        "target": "",
        "scan_type": "basic"
    }
    
    response = client.post("/invoke-pentest", json=payload)
    assert response.status_code == 422  # Validation error

def test_invoke_pentest_comprehensive():
    """Test comprehensive penetration test"""
    payload = {
        "target": "192.168.1.1",
        "scan_type": "comprehensive",
        "timeout": 300
    }
    
    response = client.post("/invoke-pentest", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "started"

def test_get_nonexistent_task_status():
    """Test getting status of non-existent task"""
    response = client.get("/status/nonexistent-task-id")
    assert response.status_code == 404

def test_get_nonexistent_report():
    """Test getting non-existent report"""
    response = client.get("/reports/nonexistent-report-id")
    assert response.status_code == 404

def test_list_reports():
    """Test listing reports"""
    response = client.get("/reports")
    assert response.status_code == 200
    data = response.json()
    assert "reports" in data
    assert "total" in data

def test_list_reports_with_pagination():
    """Test listing reports with pagination"""
    response = client.get("/reports?skip=0&limit=5")
    assert response.status_code == 200
    data = response.json()
    assert "reports" in data
    assert isinstance(data["reports"], list)

@pytest.mark.asyncio
async def test_concurrent_requests():
    """Test concurrent penetration test requests"""
    payload = {
        "target": "127.0.0.1",
        "scan_type": "basic"
    }
    
    # Create multiple concurrent requests
    tasks = []
    for i in range(3):
        tasks.append(asyncio.create_task(
            asyncio.to_thread(client.post, "/invoke-pentest", json=payload)
        ))
    
    responses = await asyncio.gather(*tasks)
    
    # All requests should succeed
    for response in responses:
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
