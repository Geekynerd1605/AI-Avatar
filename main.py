from fastapi import FastAPI, HTTPException, UploadFile, File, Form, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any
import uuid
import asyncio
from datetime import datetime
import os
import shutil

from config.settings import settings, ensure_directories
from services.session_manager import SessionManager
from services.streaming_service import StreamingService
from workers.task_queue import TaskQueue
import logging

# Configure logging
logging.basicConfig(level=getattr(logging, settings.log_level))
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Real-time AI Avatar Streaming System"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
session_manager = SessionManager()
streaming_service = StreamingService()
task_queue = TaskQueue()

# Ensure directories exist
ensure_directories()


# Pydantic models
class SessionCreate(BaseModel):
    script: str
    avatar_photo: str  # Base64 or file path
    background_video: str  # File path
    logo: Optional[str] = None  # File path


class SessionResponse(BaseModel):
    session_id: str
    status: str
    created_at: datetime
    script: str
    streaming_url: Optional[str] = None


class SessionStatus(BaseModel):
    session_id: str
    status: str
    progress: float
    current_step: str
    fps: Optional[float] = None
    latency: Optional[float] = None
    error: Optional[str] = None


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Starting AI Avatar Streaming System...")
    await session_manager.initialize()
    await streaming_service.initialize()
    await task_queue.initialize()
    logger.info("System initialized successfully")


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down AI Avatar Streaming System...")
    await session_manager.cleanup()
    await streaming_service.cleanup()
    await task_queue.cleanup()
    logger.info("System shutdown complete")


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "AI Avatar Streaming System",
        "version": settings.app_version,
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "services": {
            "session_manager": await session_manager.health_check(),
            "streaming_service": await streaming_service.health_check(),
            "task_queue": await task_queue.health_check()
        }
    }


@app.post("/sessions", response_model=SessionResponse)
async def create_session(
    background_tasks: BackgroundTasks,
    script: str = Form(...),
    avatar: UploadFile = File(...),
    background: UploadFile = File(...),
    logo: Optional[UploadFile] = File(None)
):
    """Create a new avatar session"""
    try:
        # Generate session ID
        session_id = str(uuid.uuid4())
        
        # Validate file sizes
        max_size = int(settings.max_file_size.replace("MB", "")) * 1024 * 1024
        if avatar.size > max_size or background.size > max_size:
            raise HTTPException(status_code=413, detail="File size too large")
        
        # Save uploaded files
        avatar_path = os.path.join(settings.upload_dir, f"{session_id}_avatar.jpg")
        background_path = os.path.join(settings.upload_dir, f"{session_id}_background.mp4")
        logo_path = None
        
        with open(avatar_path, "wb") as f:
            shutil.copyfileobj(avatar.file, f)
        
        with open(background_path, "wb") as f:
            shutil.copyfileobj(background.file, f)
        
        if logo:
            logo_path = os.path.join(settings.upload_dir, f"{session_id}_logo.png")
            with open(logo_path, "wb") as f:
                shutil.copyfileobj(logo.file, f)
        
        # Create session
        session_data = {
            "session_id": session_id,
            "script": script,
            "avatar_path": avatar_path,
            "background_path": background_path,
            "logo_path": logo_path,
            "status": "created",
            "created_at": datetime.utcnow()
        }
        
        await session_manager.create_session(session_data)
        
        # Start processing in background
        background_tasks.add_task(
            task_queue.process_session,
            session_id,
            session_data
        )
        
        return SessionResponse(
            session_id=session_id,
            status="created",
            created_at=session_data["created_at"],
            script=script
        )
        
    except Exception as e:
        logger.error(f"Error creating session: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/sessions/{session_id}/start")
async def start_streaming(
    session_id: str,
    protocol: str = "rtmp"
):
    """Start streaming for a session"""
    try:
        session = await session_manager.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        if session["status"] != "ready":
            raise HTTPException(status_code=400, detail="Session not ready for streaming")
        
        # Start streaming
        streaming_url = await streaming_service.start_streaming(
            session_id, 
            protocol,
            session
        )
        
        # Update session status
        await session_manager.update_session_status(session_id, "streaming")
        
        return {
            "session_id": session_id,
            "streaming_url": streaming_url,
            "protocol": protocol,
            "status": "streaming"
        }
        
    except Exception as e:
        logger.error(f"Error starting streaming: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/sessions/{session_id}/status", response_model=SessionStatus)
async def get_session_status(session_id: str):
    """Get session status and progress"""
    try:
        session = await session_manager.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Get streaming metrics if available
        metrics = await streaming_service.get_session_metrics(session_id)
        
        return SessionStatus(
            session_id=session_id,
            status=session["status"],
            progress=session.get("progress", 0.0),
            current_step=session.get("current_step", "idle"),
            fps=metrics.get("fps"),
            latency=metrics.get("latency"),
            error=session.get("error")
        )
        
    except Exception as e:
        logger.error(f"Error getting session status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    """Stop and cleanup a session"""
    try:
        # Stop streaming if active
        await streaming_service.stop_streaming(session_id)
        
        # Cleanup session
        await session_manager.delete_session(session_id)
        
        # Cleanup files
        files_to_remove = [
            f"{session_id}_avatar.jpg",
            f"{session_id}_background.mp4",
            f"{session_id}_logo.png",
            f"{session_id}_output.mp4"
        ]
        
        for filename in files_to_remove:
            filepath = os.path.join(settings.upload_dir, filename)
            if os.path.exists(filepath):
                os.remove(filepath)
        
        return {"message": "Session deleted successfully"}
        
    except Exception as e:
        logger.error(f"Error deleting session: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/sessions")
async def list_sessions():
    """List all active sessions"""
    try:
        sessions = await session_manager.list_sessions()
        return {"sessions": sessions}
        
    except Exception as e:
        logger.error(f"Error listing sessions: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
        log_level=settings.log_level.lower()
    )
