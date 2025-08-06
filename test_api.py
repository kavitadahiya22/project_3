"""
Test script to validate API endpoints
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_health_endpoint():
    """Test the health endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Health endpoint: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Health endpoint error: {e}")
        return False

def test_start_pentest():
    """Test starting a penetration test"""
    try:
        payload = {
            "target": "127.0.0.1",
            "scan_type": "basic",
            "ports": [22, 80, 443, 8080],
            "description": "Test penetration test"
        }
        
        response = requests.post(f"{BASE_URL}/invoke-pentest", json=payload)
        print(f"Start pentest: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            return response.json().get("task_id")
        return None
    except Exception as e:
        print(f"Start pentest error: {e}")
        return None

def test_task_status(task_id):
    """Test getting task status"""
    try:
        response = requests.get(f"{BASE_URL}/status/{task_id}")
        print(f"Task status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Task status error: {e}")
        return False

def main():
    print("Testing API endpoints...")
    
    # Test health endpoint
    if not test_health_endpoint():
        print("Health endpoint failed!")
        return
    
    print("\n" + "="*50 + "\n")
    
    # Test starting a pentest
    task_id = test_start_pentest()
    if not task_id:
        print("Start pentest failed!")
        return
    
    print(f"\nTask ID: {task_id}")
    print("\n" + "="*50 + "\n")
    
    # Test task status
    if not test_task_status(task_id):
        print("Task status failed!")
        return
    
    print("\nAll API tests completed successfully!")

if __name__ == "__main__":
    main()
