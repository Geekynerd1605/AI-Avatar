from typing import Dict, Any, List
import asyncio
import logging
import os
import torch
import numpy as np
import cv2
from PIL import Image

logger = logging.getLogger(__name__)


class MatteWorker:
    """Video matting worker using RVM (Robust Video Matting)"""
    
    def __init__(self):
        self.model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
    
    async def initialize(self):
        """Initialize RVM model"""
        try:
            from config.settings import settings
            
            logger.info("Loading RVM model...")
            
            # Load RVM model
            model_path = settings.rvm_model_path
            if not os.path.exists(model_path):
                raise FileNotFoundError(f"RVM model not found: {model_path}")
            
            # This is a placeholder implementation
            # In production, you would load the actual RVM model
            self.model = await self._load_rvm_model(model_path)
            
            logger.info("RVM model loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading RVM model: {str(e)}")
            raise
    
    async def _load_rvm_model(self, model_path: str):
        """Load RVM model"""
        # This is a placeholder implementation
        # In production, you would load the actual RVM model
        return {"model_path": model_path, "device": self.device}
    
    async def process(self, session_id: str, session_data: Dict[str, Any]):
        """Process video matting for a session"""
        try:
            if not self.model:
                await self.initialize()
            
            # Get synced frames
            synced_frames = session_data["synced_frames"]
            
            # Generate alpha mattes
            alpha_mattes = await self._generate_alpha_mattes(
                session_id,
                synced_frames
            )
            
            # Update session data
            session_data["alpha_mattes"] = alpha_mattes
            
            logger.info(f"Video matting completed for session {session_id}")
            
        except Exception as e:
            logger.error(f"Error in video matting: {str(e)}")
            raise
    
    async def _generate_alpha_mattes(
        self, 
        session_id: str, 
        frames: List[np.ndarray]
    ) -> List[np.ndarray]:
        """Generate alpha mattes for video frames"""
        
        # Create output directory
        output_dir = os.path.join("data", "temp", session_id, "mattes")
        os.makedirs(output_dir, exist_ok=True)
        
        alpha_mattes = []
        
        # Process frames
        for i, frame in enumerate(frames):
            logger.info(f"Processing matte for frame {i+1}/{len(frames)}")
            
            # Generate alpha matte for frame
            alpha_matte = await self._generate_frame_matte(frame)
            alpha_mattes.append(alpha_matte)
            
            # Save alpha matte
            matte_path = os.path.join(output_dir, f"alpha_{i:06d}.png")
            cv2.imwrite(matte_path, alpha_matte)
        
        return alpha_mattes
    
    async def _generate_frame_matte(self, frame: np.ndarray) -> np.ndarray:
        """Generate alpha matte for a single frame"""
        
        # This is a simplified implementation using OpenCV
        # In production, you would use the actual RVM model
        
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Use GrabCut for foreground segmentation
        mask = np.zeros(gray.shape[:2], np.uint8)
        bgd_model = np.zeros((1, 65), np.float64)
        fgd_model = np.zeros((1, 65), np.float64)
        
        # Define rectangle for GrabCut (center region)
        h, w = gray.shape
        rect = (w//4, h//4, w//2, h//2)
        
        # Apply GrabCut
        cv2.grabCut(frame, mask, rect, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_RECT)
        
        # Create alpha matte
        alpha_matte = np.where((mask == 2) | (mask == 0), 0, 255).astype(np.uint8)
        
        # Apply morphological operations to clean up the matte
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        alpha_matte = cv2.morphologyEx(alpha_matte, cv2.MORPH_CLOSE, kernel)
        alpha_matte = cv2.morphologyEx(alpha_matte, cv2.MORPH_OPEN, kernel)
        
        # Apply Gaussian blur for smoother edges
        alpha_matte = cv2.GaussianBlur(alpha_matte, (5, 5), 0)
        
        return alpha_matte
    
    async def _refine_matte(self, alpha_matte: np.ndarray) -> np.ndarray:
        """Refine alpha matte using edge detection"""
        
        # Find edges
        edges = cv2.Canny(alpha_matte, 50, 150)
        
        # Dilate edges slightly
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        edges = cv2.dilate(edges, kernel, iterations=1)
        
        # Use edges to refine matte
        refined_matte = alpha_matte.copy()
        
        # Smooth transitions near edges
        refined_matte = cv2.bilateralFilter(refined_matte, 9, 75, 75)
        
        return refined_matte
