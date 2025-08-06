"""
Simple test script to check if the application starts
"""
import asyncio
import sys
import os

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

async def test_imports():
    """Test if all modules can be imported"""
    try:
        print("Testing imports...")
        
        # Test configuration
        from app.config import settings
        print("✅ Configuration loaded")
        
        # Test models
        from app.models.pentest import PentestRequest, PentestResponse
        from app.models.report import ReportResponse
        print("✅ Models imported")
        
        # Test agents
        from app.agents.network_scanner import NetworkScannerAgent
        from app.agents.vulnerability_scanner import VulnerabilityScannerAgent
        from app.agents.report_generator import ReportGeneratorAgent
        print("✅ Agents imported")
        
        # Test services
        from app.services.pentest_service import PentestService
        from app.services.ollama_service import OllamaService
        from app.services.pdf_service import PDFService
        print("✅ Services imported")
        
        # Test main app
        from app.main import app
        print("✅ FastAPI app imported")
        
        print("\n🎉 All imports successful!")
        return True
        
    except Exception as e:
        print(f"❌ Import failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_basic_functionality():
    """Test basic functionality"""
    try:
        print("\nTesting basic functionality...")
        
        # Test PentestRequest model
        from app.models.pentest import PentestRequest, ScanType
        request = PentestRequest(target="127.0.0.1", scan_type=ScanType.BASIC)
        print("✅ PentestRequest model works")
        
        # Test configuration
        from app.config import settings
        print(f"✅ MongoDB URL: {settings.MONGO_URL}")
        print(f"✅ Ollama URL: {settings.OLLAMA_BASE_URL}")
        
        print("\n🎉 Basic functionality test passed!")
        return True
        
    except Exception as e:
        print(f"❌ Functionality test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Main test function"""
    print("🧪 Starting application tests...\n")
    
    # Test imports
    import_success = await test_imports()
    
    if import_success:
        # Test basic functionality
        func_success = await test_basic_functionality()
        
        if func_success:
            print("\n✅ All tests passed! The application is ready.")
            print("\nNext steps:")
            print("1. Start MongoDB: docker-compose up -d mongodb")
            print("2. Start Ollama and pull model: ollama pull deepseek-coder")
            print("3. Start the API: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload")
        else:
            print("\n❌ Functionality tests failed.")
    else:
        print("\n❌ Import tests failed.")

if __name__ == "__main__":
    asyncio.run(main())
