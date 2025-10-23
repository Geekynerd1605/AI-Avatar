from typing import Dict, Any, Optional
import asyncio
import logging
import subprocess
import os
from datetime import datetime

logger = logging.getLogger(__name__)


class StreamingService:
    """Manages RTMP and WebRTC streaming"""
    
    def __init__(self):
        self.active_streams: Dict[str, Dict[str, Any]] = {}
        self.stream_processes: Dict[str, subprocess.Popen] = {}
    
    async def initialize(self):
        """Initialize streaming service"""
        logger.info("Streaming service initialized")
    
    async def cleanup(self):
        """Cleanup streaming service"""
        # Stop all active streams
        for session_id in list(self.active_streams.keys()):
            await self.stop_streaming(session_id)
        
        logger.info("Streaming service cleanup complete")
    
    async def start_streaming(
        self, 
        session_id: str, 
        protocol: str,
        session_data: Dict[str, Any]
    ) -> str:
        """Start streaming for a session"""
        try:
            if protocol == "rtmp":
                return await self._start_rtmp_streaming(session_id, session_data)
            elif protocol == "webrtc":
                return await self._start_webrtc_streaming(session_id, session_data)
            else:
                raise ValueError(f"Unsupported protocol: {protocol}")
        
        except Exception as e:
            logger.error(f"Error starting streaming: {str(e)}")
            raise
    
    async def _start_rtmp_streaming(
        self, 
        session_id: str, 
        session_data: Dict[str, Any]
    ) -> str:
        """Start RTMP streaming"""
        from config.settings import settings
        
        # Generate RTMP URL
        rtmp_url = f"{settings.rtmp_server_url}/{settings.rtmp_key_prefix}_{session_id}"
        
        # Prepare FFmpeg command for RTMP streaming
        output_path = os.path.join(settings.output_dir, f"{session_id}_stream.mp4")
        
        # FFmpeg command to stream the processed video
        ffmpeg_cmd = [
            "ffmpeg",
            "-re",  # Read input at native frame rate
            "-i", output_path,
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-tune", "zerolatency",
            "-pix_fmt", "yuv420p",
            "-g", "50",  # GOP size
            "-keyint_min", "25",
            "-c:a", "aac",
            "-b:a", "128k",
            "-f", "flv",
            rtmp_url
        ]
        
        # Start FFmpeg process
        process = subprocess.Popen(
            ffmpeg_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        self.stream_processes[session_id] = process
        self.active_streams[session_id] = {
            "protocol": "rtmp",
            "url": rtmp_url,
            "process": process,
            "started_at": datetime.utcnow(),
            "status": "streaming"
        }
        
        logger.info(f"Started RTMP streaming for session {session_id}: {rtmp_url}")
        return rtmp_url
    
    async def _start_webrtc_streaming(
        self, 
        session_id: str, 
        session_data: Dict[str, Any]
    ) -> str:
        """Start WebRTC streaming"""
        from config.settings import settings
        
        # For WebRTC, we'll use aiortc
        # This is a simplified implementation
        webrtc_url = f"webrtc://localhost:8080/{session_id}"
        
        self.active_streams[session_id] = {
            "protocol": "webrtc",
            "url": webrtc_url,
            "started_at": datetime.utcnow(),
            "status": "streaming"
        }
        
        logger.info(f"Started WebRTC streaming for session {session_id}: {webrtc_url}")
        return webrtc_url
    
    async def stop_streaming(self, session_id: str):
        """Stop streaming for a session"""
        if session_id in self.active_streams:
            stream_info = self.active_streams[session_id]
            
            # Stop FFmpeg process if running
            if session_id in self.stream_processes:
                process = self.stream_processes[session_id]
                process.terminate()
                process.wait()
                del self.stream_processes[session_id]
            
            # Update status
            stream_info["status"] = "stopped"
            stream_info["stopped_at"] = datetime.utcnow()
            
            logger.info(f"Stopped streaming for session {session_id}")
    
    async def get_session_metrics(self, session_id: str) -> Dict[str, Any]:
        """Get streaming metrics for a session"""
        if session_id not in self.active_streams:
            return {}
        
        stream_info = self.active_streams[session_id]
        
        # Calculate metrics
        started_at = stream_info["started_at"]
        duration = (datetime.utcnow() - started_at).total_seconds()
        
        # Mock metrics - in production, these would come from FFmpeg/WebRTC stats
        metrics = {
            "fps": 25.0,
            "latency": 0.3,  # 300ms
            "bitrate": 2000,  # kbps
            "duration": duration,
            "status": stream_info["status"]
        }
        
        return metrics
    
    async def health_check(self) -> Dict[str, Any]:
        """Health check for streaming service"""
        return {
            "status": "healthy",
            "active_streams": len(self.active_streams),
            "protocols": ["rtmp", "webrtc"]
        }
