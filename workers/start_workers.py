#!/usr/bin/env python3
"""
Start all workers for the AI Avatar system
"""

import asyncio
import logging
import signal
import sys
from typing import Dict, Any

from workers.task_queue import TaskQueue
from workers.tts_worker import TTSWorker
from workers.motion_worker import MotionWorker
from workers.avatar_worker import AvatarWorker
from workers.lipsync_worker import LipSyncWorker
from workers.matte_worker import MatteWorker
from workers.compositor_worker import CompositorWorker

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class WorkerManager:
    """Manages all workers"""
    
    def __init__(self):
        self.workers = {}
        self.running = False
    
    async def start_workers(self):
        """Start all workers"""
        logger.info("Starting AI Avatar workers...")
        
        # Initialize workers
        self.workers = {
            "tts": TTSWorker(),
            "motion": MotionWorker(),
            "avatar": AvatarWorker(),
            "lipsync": LipSyncWorker(),
            "matte": MatteWorker(),
            "compositor": CompositorWorker()
        }
        
        # Initialize each worker
        for name, worker in self.workers.items():
            try:
                await worker.initialize()
                logger.info(f"Worker {name} initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize worker {name}: {str(e)}")
                raise
        
        self.running = True
        logger.info("All workers started successfully")
        
        # Keep workers running
        try:
            while self.running:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            logger.info("Received interrupt signal")
        finally:
            await self.stop_workers()
    
    async def stop_workers(self):
        """Stop all workers"""
        logger.info("Stopping workers...")
        self.running = False
        
        # Cleanup workers
        for name, worker in self.workers.items():
            try:
                if hasattr(worker, 'cleanup'):
                    await worker.cleanup()
                logger.info(f"Worker {name} stopped")
            except Exception as e:
                logger.error(f"Error stopping worker {name}: {str(e)}")
        
        logger.info("All workers stopped")


async def main():
    """Main function"""
    worker_manager = WorkerManager()
    
    # Setup signal handlers
    def signal_handler(signum, frame):
        logger.info(f"Received signal {signum}")
        asyncio.create_task(worker_manager.stop_workers())
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        await worker_manager.start_workers()
    except Exception as e:
        logger.error(f"Error in worker manager: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
