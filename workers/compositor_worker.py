from typing import Dict, Any, List
import asyncio
import logging
import os
import numpy as np
import cv2
from PIL import Image
import subprocess

logger = logging.getLogger(__name__)


class CompositorWorker:
    """Video compositing worker"""
    
    def __init__(self):
        self.temp_dir = "data/temp"
        self.output_dir = "data/outputs"
    
    async def initialize(self):
        """Initialize compositor"""
        logger.info("Compositor initialized")
    
    async def process(self, session_id: str, session_data: Dict[str, Any]):
        """Process video compositing for a session"""
        try:
            # Get processed data
            synced_frames = session_data["synced_frames"]
            alpha_mattes = session_data["alpha_mattes"]
            background_path = session_data["background_path"]
            logo_path = session_data.get("logo_path")
            audio_path = session_data["audio_path"]
            
            # Composite video
            output_video_path = await self._composite_video(
                session_id,
                synced_frames,
                alpha_mattes,
                background_path,
                logo_path,
                audio_path
            )
            
            # Update session data
            session_data["output_video_path"] = output_video_path
            
            logger.info(f"Video compositing completed for session {session_id}")
            
        except Exception as e:
            logger.error(f"Error in video compositing: {str(e)}")
            raise
    
    async def _composite_video(
        self,
        session_id: str,
        foreground_frames: List[np.ndarray],
        alpha_mattes: List[np.ndarray],
        background_path: str,
        logo_path: str,
        audio_path: str
    ) -> str:
        """Composite final video"""
        
        # Create output directory
        output_dir = os.path.join(self.output_dir, session_id)
        os.makedirs(output_dir, exist_ok=True)
        
        # Load background video
        background_cap = cv2.VideoCapture(background_path)
        background_fps = background_cap.get(cv2.CAP_PROP_FPS)
        background_width = int(background_cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        background_height = int(background_cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # Load logo if provided
        logo_image = None
        if logo_path and os.path.exists(logo_path):
            logo_image = cv2.imread(logo_path, cv2.IMREAD_UNCHANGED)
        
        # Composite frames
        composite_frames = []
        frame_count = len(foreground_frames)
        
        for i in range(frame_count):
            logger.info(f"Compositing frame {i+1}/{frame_count}")
            
            # Get background frame
            ret, background_frame = background_cap.read()
            if not ret:
                # Loop background video if needed
                background_cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ret, background_frame = background_cap.read()
            
            # Resize background to match output resolution
            background_frame = cv2.resize(background_frame, (1280, 720))
            
            # Get foreground frame and alpha matte
            foreground_frame = foreground_frames[i]
            alpha_matte = alpha_mattes[i]
            
            # Resize foreground and alpha to match background
            foreground_frame = cv2.resize(foreground_frame, (1280, 720))
            alpha_matte = cv2.resize(alpha_matte, (1280, 720))
            
            # Composite foreground onto background
            composite_frame = await self._composite_frame(
                background_frame,
                foreground_frame,
                alpha_matte
            )
            
            # Add logo if provided
            if logo_image is not None:
                composite_frame = await self._add_logo(
                    composite_frame,
                    logo_image
                )
            
            composite_frames.append(composite_frame)
        
        # Release background video
        background_cap.release()
        
        # Save composite frames as video
        output_video_path = os.path.join(output_dir, f"{session_id}_composite.mp4")
        await self._save_video_with_audio(
            composite_frames,
            audio_path,
            output_video_path,
            fps=25
        )
        
        return output_video_path
    
    async def _composite_frame(
        self,
        background: np.ndarray,
        foreground: np.ndarray,
        alpha: np.ndarray
    ) -> np.ndarray:
        """Composite a single frame using alpha blending"""
        
        # Normalize alpha to 0-1 range
        alpha_normalized = alpha.astype(np.float32) / 255.0
        
        # Convert to 3-channel alpha
        alpha_3ch = cv2.merge([alpha_normalized, alpha_normalized, alpha_normalized])
        
        # Alpha blend
        composite = (foreground * alpha_3ch + background * (1 - alpha_3ch)).astype(np.uint8)
        
        return composite
    
    async def _add_logo(
        self,
        frame: np.ndarray,
        logo: np.ndarray
    ) -> np.ndarray:
        """Add logo overlay to frame"""
        
        # Resize logo to appropriate size
        logo_height = 100
        logo_width = int(logo.shape[1] * logo_height / logo.shape[0])
        logo_resized = cv2.resize(logo, (logo_width, logo_height))
        
        # Position logo in bottom-right corner
        frame_height, frame_width = frame.shape[:2]
        x_offset = frame_width - logo_width - 20
        y_offset = frame_height - logo_height - 20
        
        # Handle logo with alpha channel
        if logo_resized.shape[2] == 4:  # RGBA
            logo_rgb = logo_resized[:, :, :3]
            logo_alpha = logo_resized[:, :, 3].astype(np.float32) / 255.0
            
            # Extract region of interest
            roi = frame[y_offset:y_offset+logo_height, x_offset:x_offset+logo_width]
            
            # Alpha blend logo
            logo_alpha_3ch = cv2.merge([logo_alpha, logo_alpha, logo_alpha])
            blended = (logo_rgb * logo_alpha_3ch + roi * (1 - logo_alpha_3ch)).astype(np.uint8)
            
            # Place back in frame
            frame[y_offset:y_offset+logo_height, x_offset:x_offset+logo_width] = blended
        else:  # RGB
            frame[y_offset:y_offset+logo_height, x_offset:x_offset+logo_width] = logo_resized
        
        return frame
    
    async def _save_video_with_audio(
        self,
        frames: List[np.ndarray],
        audio_path: str,
        output_path: str,
        fps: int = 25
    ):
        """Save frames as video with audio using FFmpeg"""
        
        # Save frames as temporary video
        temp_video_path = output_path.replace(".mp4", "_temp.mp4")
        
        # Write frames to temporary video
        height, width = frames[0].shape[:2]
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(temp_video_path, fourcc, fps, (width, height))
        
        for frame in frames:
            writer.write(frame)
        
        writer.release()
        
        # Combine video with audio using FFmpeg
        ffmpeg_cmd = [
            "ffmpeg",
            "-i", temp_video_path,
            "-i", audio_path,
            "-c:v", "copy",
            "-c:a", "aac",
            "-shortest",
            "-y",  # Overwrite output file
            output_path
        ]
        
        try:
            subprocess.run(ffmpeg_cmd, check=True, capture_output=True)
            
            # Remove temporary video
            os.remove(temp_video_path)
            
        except subprocess.CalledProcessError as e:
            logger.error(f"FFmpeg error: {e.stderr.decode()}")
            raise
