"""
Test Ollama connectivity and model availability
"""
import requests
import json

def test_ollama_connection():
    """Test Ollama API connection"""
    try:
        response = requests.get("http://localhost:11434/api/tags")
        if response.status_code == 200:
            models = response.json()
            print("Ollama is running!")
            print("Available models:")
            for model in models.get("models", []):
                print(f"  - {model.get('name', 'Unknown')}")
            return True
        else:
            print(f"Ollama API returned: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("Cannot connect to Ollama. Is it running on localhost:11434?")
        return False
    except Exception as e:
        print(f"Error testing Ollama: {e}")
        return False

def test_ollama_model(model_name="deepseek-coder"):
    """Test if specific model is available"""
    try:
        payload = {
            "model": model_name,
            "prompt": "Hello, this is a test prompt.",
            "stream": False
        }
        
        response = requests.post("http://localhost:11434/api/generate", json=payload)
        if response.status_code == 200:
            print(f"Model '{model_name}' is working!")
            result = response.json()
            print(f"Response: {result.get('response', 'No response')[:100]}...")
            return True
        else:
            print(f"Model test failed: {response.status_code}")
            print(response.text)
            return False
    except Exception as e:
        print(f"Error testing model: {e}")
        return False

if __name__ == "__main__":
    print("Testing Ollama connectivity...")
    
    if test_ollama_connection():
        print("\n" + "="*50 + "\n")
        print("Testing deepseek-coder model...")
        test_ollama_model("deepseek-coder")
    else:
        print("\nTo install and run Ollama:")
        print("1. Download from: https://ollama.ai/")
        print("2. Install and run: ollama run deepseek-coder")
        print("3. The model will be downloaded automatically")
