"""
FastAPI application for Excel Power Query Extractor.

This module provides a REST API interface using FastAPI with async support,
file upload handling, and comprehensive API documentation.
"""

import asyncio
import tempfile
from pathlib import Path
from typing import List, Optional

try:
    from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks, Depends
    from fastapi.responses import JSONResponse, FileResponse
    from fastapi.middleware.cors import CORSMiddleware
    import uvicorn
    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False

from pydantic import BaseModel

from ...core.models import ProcessingOptions, ProcessingResult
from ...core.orchestrator import OrchestrationManager
from ...utils.config import ConfigurationManager
from ...utils.logging import setup_logging, get_logger
from ...utils.file_utils import TempFileManager


logger = get_logger(__name__)


# API Models
class AnalysisRequest(BaseModel):
    """Request model for file analysis."""
    include_security_scan: bool = True
    include_dependency_analysis: bool = True
    output_formats: List[str] = ["json"]
    timeout_seconds: int = 1800


class AnalysisResponse(BaseModel):
    """Response model for file analysis."""
    success: bool
    processing_time: float
    file_name: str
    query_count: int
    security_risk_score: float
    has_dependencies: bool
    warnings: List[str] = []
    error_message: Optional[str] = None


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str
    version: str
    uptime_seconds: float


# Global application state
app_state = {
    "config_manager": None,
    "orchestrator": None,
    "startup_time": None,
}


def create_app(config_path: Optional[Path] = None) -> FastAPI:
    """
    Create and configure the FastAPI application.
    
    Args:
        config_path: Optional path to configuration file
        
    Returns:
        Configured FastAPI application
    """
    if not FASTAPI_AVAILABLE:
        raise ImportError("FastAPI is required for API interface. Install with: pip install excel-pq-extractor[api]")
    
    # Create FastAPI app
    app = FastAPI(
        title="Excel Power Query Extractor API",
        description="REST API for analyzing Excel Power Query connections and M code",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Store config path
    app.state.config_path = config_path
    
    return app


# Create app instance
app = create_app()


@app.on_event("startup")
async def startup_event():
    """Initialize application on startup."""
    
    import time
    app_state["startup_time"] = time.time()
    
    try:
        logger.info("Starting Excel Power Query Extractor API")
        
        # Initialize configuration
        config_manager = ConfigurationManager(app.state.config_path)
        await config_manager.initialize()
        app_state["config_manager"] = config_manager
        
        # Setup logging
        setup_logging(config_manager.get("logging", {}))
        
        # Initialize orchestrator
        orchestrator = OrchestrationManager(config_manager)
        await orchestrator.initialize()
        app_state["orchestrator"] = orchestrator
        
        logger.info("API startup completed successfully")
        
    except Exception as e:
        logger.error("API startup failed", error=str(e))
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """Clean up resources on shutdown."""
    
    try:
        logger.info("Shutting down Excel Power Query Extractor API")
        
        if app_state["orchestrator"]:
            await app_state["orchestrator"].cleanup()
        
        logger.info("API shutdown completed")
        
    except Exception as e:
        logger.error("API shutdown error", error=str(e))


def get_orchestrator() -> OrchestrationManager:
    """Dependency to get the orchestrator instance."""
    if not app_state["orchestrator"]:
        raise HTTPException(status_code=503, detail="Service not initialized")
    return app_state["orchestrator"]


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    
    import time
    from ... import __version__
    
    uptime = time.time() - (app_state["startup_time"] or time.time())
    
    return HealthResponse(
        status="healthy",
        version=__version__,
        uptime_seconds=uptime
    )


@app.get("/")
async def root():
    """Root endpoint with API information."""
    
    return {
        "name": "Excel Power Query Extractor API",
        "version": "1.0.0",
        "description": "REST API for analyzing Excel Power Query connections",
        "docs_url": "/docs",
        "health_url": "/health"
    }


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    request: AnalysisRequest = AnalysisRequest(),
    orchestrator: OrchestrationManager = Depends(get_orchestrator)
):
    """
    Analyze an Excel file for Power Query connections.
    
    Args:
        file: Excel file to analyze
        request: Analysis options
        orchestrator: Orchestrator dependency
        
    Returns:
        Analysis results
    """
    
    # Validate file type
    if not file.filename or not file.filename.lower().endswith(('.xlsx', '.xlsm', '.xlsb')):
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Only Excel files (.xlsx, .xlsm, .xlsb) are supported."
        )
    
    # Create temporary file
    with TempFileManager() as temp_manager:
        try:
            # Save uploaded file
            temp_file = temp_manager.create_temp_file(
                suffix=Path(file.filename).suffix,
                prefix="api_upload_"
            )
            
            with open(temp_file, 'wb') as f:
                content = await file.read()
                f.write(content)
            
            logger.info("File uploaded for analysis", filename=file.filename, size=len(content))
            
            # Create processing options
            options = ProcessingOptions(
                include_security_scan=request.include_security_scan,
                include_dependency_analysis=request.include_dependency_analysis,
                output_formats=request.output_formats,
                timeout_seconds=request.timeout_seconds
            )
            
            # Process file
            result = await orchestrator.process_file(temp_file, options)
            
            # Create response
            response = AnalysisResponse(
                success=result.success,
                processing_time=result.processing_time,
                file_name=file.filename,
                query_count=len(result.data.queries) if result.data else 0,
                security_risk_score=result.data.get_security_risk_score() if result.data else 0.0,
                has_dependencies=bool(result.data and result.data.dependencies and result.data.dependencies.edges),
                warnings=result.warnings,
                error_message=result.error_message
            )
            
            logger.info("File analysis completed", 
                       filename=file.filename,
                       success=result.success,
                       processing_time=result.processing_time)
            
            return response
            
        except Exception as e:
            logger.error("File analysis failed", filename=file.filename, error=str(e))
            raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.post("/analyze-detailed")
async def analyze_file_detailed(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    request: AnalysisRequest = AnalysisRequest(),
    orchestrator: OrchestrationManager = Depends(get_orchestrator)
):
    """
    Analyze an Excel file and return detailed results.
    
    Args:
        file: Excel file to analyze
        request: Analysis options
        orchestrator: Orchestrator dependency
        
    Returns:
        Detailed analysis results including full data
    """
    
    # Similar to analyze_file but returns full ProcessingResult data
    # TODO: Implement detailed response with full analysis data
    
    raise HTTPException(status_code=501, detail="Detailed analysis endpoint not yet implemented")


@app.get("/formats")
async def get_supported_formats():
    """Get list of supported file formats and output formats."""
    
    return {
        "input_formats": [".xlsx", ".xlsm", ".xlsb"],
        "output_formats": ["json", "html", "excel", "csv"],
        "default_output_format": "json"
    }


@app.get("/config")
async def get_configuration():
    """Get current configuration (non-sensitive parts)."""
    
    if not app_state["config_manager"]:
        raise HTTPException(status_code=503, detail="Configuration not available")
    
    config = app_state["config_manager"]
    
    # Return non-sensitive configuration
    return {
        "processing": {
            "max_file_size_mb": config.get("processing.max_file_size_mb"),
            "max_memory_mb": config.get("processing.max_memory_mb"),
            "timeout_seconds": config.get("processing.timeout_seconds"),
            "concurrent_files": config.get("processing.concurrent_files"),
        },
        "excel": {
            "supported_formats": config.get("excel.supported_formats"),
        },
        "security": {
            "scan_enabled": config.get("security.scan_enabled"),
        },
        "reporting": {
            "supported_formats": config.get("reporting.supported_formats"),
            "default_format": config.get("reporting.default_format"),
        }
    }


def api_main(config_path: Optional[Path] = None, host: str = "0.0.0.0", port: int = 8000) -> None:
    """
    Main entry point for API interface.
    
    Args:
        config_path: Optional path to configuration file
        host: Host to bind to
        port: Port to bind to
    """
    
    try:
        if not FASTAPI_AVAILABLE:
            print("API Error: FastAPI is required for API interface")
            print("To use the API interface, install the api dependencies:")
            print("pip install excel-pq-extractor[api]")
            return
        
        # Update app config path
        app.state.config_path = config_path
        
        # Run the server
        uvicorn.run(
            "excel_pq_extractor.interfaces.api.app:app",
            host=host,
            port=port,
            reload=False,  # Set to True for development
            log_level="info"
        )
        
    except Exception as e:
        print(f"API Error: {e}")
        return


if __name__ == '__main__':
    api_main()