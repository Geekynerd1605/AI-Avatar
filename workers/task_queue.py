from typing import Dict, Any, List
import asyncio
import logging
from datetime import datetime
import os

logger = logging.getLogger(__name__)


class TaskQueue:
    """Manages background task processing"""
    
    def __init__(self):
        self.tasks: Dict[str, asyncio.Task] = {}
        self.workers = {
            "tts": None,
            "motion": None,
            "avatar": None,
            "lipsync": None,
            "matte": None,
            "compositor": None
        }
    
    async def initialize(self):
        """Initialize task queue and workers"""
        logger.info("Initializing task queue...")
        
        # Initialize workers
        for worker_name in self.workers.keys():
            self.workers[worker_name] = await self._create_worker(worker_name)
        
        logger.info("Task queue initialized")
    
    async def cleanup(self):
        """Cleanup task queue"""
        # Cancel all tasks
        for task in self.tasks.values():
            if not task.done():
                task.cancel()
        
        # Wait for tasks to complete
        if self.tasks:
            await asyncio.gather(*self.tasks.values(), return_exceptions=True)
        
        logger.info("Task queue cleanup complete")
    
    async def _create_worker(self, worker_name: str):
        """Create a worker instance"""
        if worker_name == "tts":
            from workers.tts_worker import TTSWorker
            return TTSWorker()
        elif worker_name == "motion":
            from workers.motion_worker import MotionWorker
            return MotionWorker()
        elif worker_name == "avatar":
            from workers.avatar_worker import AvatarWorker
            return AvatarWorker()
        elif worker_name == "lipsync":
            from workers.lipsync_worker import LipSyncWorker
            return LipSyncWorker()
        elif worker_name == "matte":
            from workers.matte_worker import MatteWorker
            return MatteWorker()
        elif worker_name == "compositor":
            from workers.compositor_worker import CompositorWorker
            return CompositorWorker()
        else:
            raise ValueError(f"Unknown worker: {worker_name}")
    
    async def process_session(self, session_id: str, session_data: Dict[str, Any]):
        """Process a complete session through the pipeline"""
        try:
            logger.info(f"Starting session processing: {session_id}")
            
            # Update session status
            from services.session_manager import SessionManager
            session_manager = SessionManager()
            await session_manager.update_session_status(
                session_id, 
                "processing", 
                progress=0.0,
                current_step="initializing"
            )
            
            # Pipeline steps
            steps = [
                ("tts", "Text-to-Speech"),
                ("motion", "Motion Generation"),
                ("avatar", "Avatar Animation"),
                ("lipsync", "Lip Sync"),
                ("matte", "Video Matting"),
                ("compositor", "Compositing")
            ]
            
            total_steps = len(steps)
            
            for i, (worker_name, step_name) in enumerate(steps):
                logger.info(f"Processing step {i+1}/{total_steps}: {step_name}")
                
                # Update progress
                progress = (i / total_steps) * 100
                await session_manager.update_session_status(
                    session_id,
                    "processing",
                    progress=progress,
                    current_step=step_name
                )
                
                # Process step
                worker = self.workers[worker_name]
                await worker.process(session_id, session_data)
                
                # Small delay to prevent overwhelming the system
                await asyncio.sleep(0.1)
            
            # Mark as ready
            await session_manager.update_session_status(
                session_id,
                "ready",
                progress=100.0,
                current_step="completed"
            )
            
            logger.info(f"Session processing completed: {session_id}")
            
        except Exception as e:
            logger.error(f"Error processing session {session_id}: {str(e)}")
            
            # Update session with error
            from services.session_manager import SessionManager
            session_manager = SessionManager()
            await session_manager.update_session_status(
                session_id,
                "error",
                error=str(e)
            )
    
    async def health_check(self) -> Dict[str, Any]:
        """Health check for task queue"""
        return {
            "status": "healthy",
            "active_tasks": len(self.tasks),
            "workers": {
                name: "healthy" if worker else "not_initialized"
                for name, worker in self.workers.items()
            }
        }
