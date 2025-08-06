"""
Penetration Testing API with CrewAI Agents
Main FastAPI application entry point
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn
import os
from typing import Dict, Any, List
import uuid

from app.config import settings
from app.models.pentest import PentestRequest, PentestResponse
from app.models.report import ReportResponse
from app.services.pentest_service import PentestService
from app.database.connection import connect_to_mongo, close_mongo_connection

# Global service instance
pentest_service = PentestService()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    await connect_to_mongo()
    await pentest_service.initialize()
    print("🚀 Penetration Testing API started successfully!")
    
    yield
    
    # Shutdown
    await close_mongo_connection()
    await pentest_service.cleanup()
    print("👋 Penetration Testing API shut down gracefully!")

# Initialize FastAPI app
app = FastAPI(
    title="Penetration Testing API",
    description="AI-powered penetration testing using CrewAI agents",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Storage for task status
task_status: Dict[str, Dict[str, Any]] = {}

@app.get("/")
async def root() -> Dict[str, Any]:
    """Root endpoint with API information"""
    return {
        "message": "Penetration Testing API with CrewAI Agents",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "invoke_pentest": "/invoke-pentest",
            "get_report": "/reports/{report_id}",
            "download_pdf": "/reports/{report_id}/pdf",
            "task_status": "/status/{task_id}"
        }
    }

@app.get("/health")
async def health_check() -> Dict[str, str]:
    """Health check endpoint"""
    return {
        "status": "healthy",
        "database": "connected",
        "ollama": "available"
    }

@app.post("/invoke-pentest", response_model=PentestResponse)
async def invoke_pentest(
    request: PentestRequest,
    background_tasks: BackgroundTasks
):
    """
    Invoke penetration testing using CrewAI agents
    
    This endpoint:
    1. Validates the request
    2. Starts the penetration testing process in background
    3. Returns task ID for tracking
    """
    try:
        # Generate unique task ID
        task_id = str(uuid.uuid4())
        
        # Initialize task status
        task_status[task_id] = {
            "status": "started",
            "progress": 0,
            "message": "Initializing penetration test...",
            "report_id": None
        }
        
        # Start penetration test in background
        background_tasks.add_task(
            run_pentest_background,
            task_id,
            request
        )
        
        return PentestResponse(
            task_id=task_id,
            status="started",
            message="Penetration test initiated successfully",
            target=request.target
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start penetration test: {str(e)}")

async def run_pentest_background(task_id: str, request: PentestRequest):
    """Run penetration test in background"""
    try:
        # Update status
        task_status[task_id].update({
            "status": "running",
            "progress": 10,
            "message": "Starting CrewAI agents..."
        })
        
        # Execute penetration test
        result = await pentest_service.execute_pentest(
            target=request.target,
            scan_type=request.scan_type,
            task_id=task_id,
            status_callback=lambda progress, message: update_task_status(task_id, progress, message)
        )
        
        # Update final status
        task_status[task_id].update({
            "status": "completed",
            "progress": 100,
            "message": "Penetration test completed successfully",
            "report_id": result.get("report_id")
        })
        
    except Exception as e:
        task_status[task_id].update({
            "status": "failed",
            "progress": 0,
            "message": f"Penetration test failed: {str(e)}"
        })

def update_task_status(task_id: str, progress: int, message: str) -> None:
    """Update task status during execution"""
    if task_id in task_status:
        task_status[task_id].update({
            "progress": progress,
            "message": message
        })

@app.get("/status/{task_id}")
async def get_task_status(task_id: str) -> Dict[str, Any]:
    """Get the status of a penetration testing task"""
    if task_id not in task_status:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return task_status[task_id]

@app.get("/reports/{report_id}", response_model=ReportResponse)
async def get_report(report_id: str):
    """Get penetration test report details"""
    try:
        report = await pentest_service.get_report(report_id)
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        
        return ReportResponse(**report)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve report: {str(e)}")

@app.get("/reports/{report_id}/pdf")
async def download_pdf_report(report_id: str):
    """Download PDF report"""
    try:
        pdf_path = await pentest_service.generate_pdf_report(report_id)
        
        if not os.path.exists(pdf_path):
            raise HTTPException(status_code=404, detail="PDF report not found")
        
        return FileResponse(
            path=pdf_path,
            media_type='application/pdf',
            filename=f"pentest_report_{report_id}.pdf"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF: {str(e)}")

@app.get("/reports")
async def list_reports(skip: int = 0, limit: int = 10) -> Dict[str, Any]:
    """List all penetration test reports"""
    try:
        reports = await pentest_service.list_reports(skip=skip, limit=limit)
        return {"reports": reports, "total": len(reports)}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list reports: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG
    )
