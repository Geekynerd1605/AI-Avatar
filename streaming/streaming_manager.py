from typing import Dict, Any, Optional
import asyncio
import logging
import subprocess
import os
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class RTMPStreamer:
    """RTMP streaming implementation"""
    
    def __init__(self):
        self.active_streams: Dict[str, subprocess.Popen] = {}
    
    async def start_stream(
        self, 
        session_id: str, 
        video_path: str, 
        rtmp_url: str
    ) -> bool:
        """Start RTMP stream"""
        try:
            # FFmpeg command for RTMP streaming
            ffmpeg_cmd = [
                "ffmpeg",
                "-re",  # Read input at native frame rate
                "-i", video_path,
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
            
            self.active_streams[session_id] = process
            
            logger.info(f"Started RTMP stream for session {session_id}: {rtmp_url}")
            return True
            
        except Exception as e:
            logger.error(f"Error starting RTMP stream: {str(e)}")
            return False
    
    async def stop_stream(self, session_id: str):
        """Stop RTMP stream"""
        if session_id in self.active_streams:
            process = self.active_streams[session_id]
            process.terminate()
            process.wait()
            del self.active_streams[session_id]
            logger.info(f"Stopped RTMP stream for session {session_id}")
    
    async def get_stream_status(self, session_id: str) -> Dict[str, Any]:
        """Get stream status"""
        if session_id not in self.active_streams:
            return {"status": "not_active"}
        
        process = self.active_streams[session_id]
        
        return {
            "status": "active" if process.poll() is None else "stopped",
            "pid": process.pid,
            "return_code": process.returncode
        }


class WebRTCStreamer:
    """WebRTC streaming implementation"""
    
    def __init__(self):
        self.active_streams: Dict[str, Dict[str, Any]] = {}
    
    async def start_stream(
        self, 
        session_id: str, 
        video_path: str
    ) -> Dict[str, Any]:
        """Start WebRTC stream"""
        try:
            # This is a simplified WebRTC implementation
            # In production, you would use aiortc or similar
            
            stream_info = {
                "session_id": session_id,
                "video_path": video_path,
                "started_at": datetime.utcnow(),
                "status": "active",
                "sdp_offer": None,
                "ice_candidates": []
            }
            
            self.active_streams[session_id] = stream_info
            
            logger.info(f"Started WebRTC stream for session {session_id}")
            return stream_info
            
        except Exception as e:
            logger.error(f"Error starting WebRTC stream: {str(e)}")
            raise
    
    async def stop_stream(self, session_id: str):
        """Stop WebRTC stream"""
        if session_id in self.active_streams:
            del self.active_streams[session_id]
            logger.info(f"Stopped WebRTC stream for session {session_id}")
    
    async def get_stream_info(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get WebRTC stream info"""
        return self.active_streams.get(session_id)
    
    async def handle_sdp_offer(self, session_id: str, sdp_offer: str) -> str:
        """Handle SDP offer and return SDP answer"""
        # This is a placeholder implementation
        # In production, you would handle WebRTC negotiation
        
        if session_id not in self.active_streams:
            raise ValueError(f"No active stream for session {session_id}")
        
        # Generate SDP answer (simplified)
        sdp_answer = f"v=0\r\no=- 0 0 IN IP4 127.0.0.1\r\ns=-\r\nt=0 0\r\na=group:BUNDLE 0\r\n"
        
        return sdp_answer
    
    async def add_ice_candidate(self, session_id: str, candidate: Dict[str, Any]):
        """Add ICE candidate"""
        if session_id in self.active_streams:
            self.active_streams[session_id]["ice_candidates"].append(candidate)


class StreamingManager:
    """Manages both RTMP and WebRTC streaming"""
    
    def __init__(self):
        self.rtmp_streamer = RTMPStreamer()
        self.webrtc_streamer = WebRTCStreamer()
    
    async def start_streaming(
        self, 
        session_id: str, 
        protocol: str, 
        video_path: str,
        rtmp_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """Start streaming with specified protocol"""
        
        if protocol == "rtmp":
            if not rtmp_url:
                raise ValueError("RTMP URL required for RTMP streaming")
            
            success = await self.rtmp_streamer.start_stream(session_id, video_path, rtmp_url)
            if success:
                return {
                    "protocol": "rtmp",
                    "url": rtmp_url,
                    "status": "active"
                }
            else:
                raise RuntimeError("Failed to start RTMP stream")
        
        elif protocol == "webrtc":
            stream_info = await self.webrtc_streamer.start_stream(session_id, video_path)
            return {
                "protocol": "webrtc",
                "session_id": session_id,
                "status": "active",
                "stream_info": stream_info
            }
        
        else:
            raise ValueError(f"Unsupported protocol: {protocol}")
    
    async def stop_streaming(self, session_id: str, protocol: str):
        """Stop streaming"""
        if protocol == "rtmp":
            await self.rtmp_streamer.stop_stream(session_id)
        elif protocol == "webrtc":
            await self.webrtc_streamer.stop_stream(session_id)
    
    async def get_streaming_status(self, session_id: str, protocol: str) -> Dict[str, Any]:
        """Get streaming status"""
        if protocol == "rtmp":
            return await self.rtmp_streamer.get_stream_status(session_id)
        elif protocol == "webrtc":
            stream_info = await self.webrtc_streamer.get_stream_info(session_id)
            return stream_info or {"status": "not_active"}
        else:
            return {"status": "unknown_protocol"}
