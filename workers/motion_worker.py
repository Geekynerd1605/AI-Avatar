from typing import Dict, Any, List
import asyncio
import logging
import os
import torch
import numpy as np
import cv2
# from mmpose.apis import MMPoseInferencer  # Commented out - complex installation

logger = logging.getLogger(__name__)


class MotionWorker:
    """Motion generation worker using pose estimation and audio-to-gesture"""
    
    def __init__(self):
        self.pose_model = None
        self.device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    
    async def initialize(self):
        """Initialize motion models"""
        try:
            from config.settings import settings
            
            logger.info("Loading pose estimation model...")
            
            # Use MediaPipe instead of MMPose for simpler installation
            try:
                import mediapipe as mp
                self.mp_pose = mp.solutions.pose
                self.pose = self.mp_pose.Pose(
                    static_image_mode=True,
                    model_complexity=2,
                    enable_segmentation=False,
                    min_detection_confidence=0.5
                )
                logger.info("MediaPipe pose model loaded successfully")
            except ImportError:
                logger.warning("MediaPipe not available, using simplified pose estimation")
                self.pose = None
            
        except Exception as e:
            logger.error(f"Error loading motion models: {str(e)}")
            raise
    
    async def process(self, session_id: str, session_data: Dict[str, Any]):
        """Process motion generation for a session"""
        try:
            if not self.pose:
                await self.initialize()
            
            # Get audio duration and generate motion sequence
            audio_duration = session_data.get("audio_duration", 10.0)
            frame_rate = 25  # FPS
            
            # Generate pose sequence based on audio
            pose_sequence = await self._generate_pose_sequence(
                session_id, 
                audio_duration, 
                frame_rate
            )
            
            # Update session data
            session_data["pose_sequence"] = pose_sequence
            session_data["motion_frames"] = len(pose_sequence)
            
            logger.info(f"Motion processing completed for session {session_id}")
            
        except Exception as e:
            logger.error(f"Error in motion processing: {str(e)}")
            raise
    
    async def _generate_pose_sequence(
        self, 
        session_id: str, 
        duration: float, 
        frame_rate: int
    ) -> List[Dict[str, Any]]:
        """Generate pose sequence for the avatar"""
        
        # Load avatar image for reference pose
        avatar_path = f"data/uploads/{session_id}_avatar.jpg"
        avatar_image = cv2.imread(avatar_path)
        
        if avatar_image is None:
            raise ValueError(f"Could not load avatar image: {avatar_path}")
        
        # Get reference pose from avatar image
        reference_pose = await self._extract_reference_pose(avatar_image)
        
        # Generate motion sequence
        total_frames = int(duration * frame_rate)
        pose_sequence = []
        
        for frame_idx in range(total_frames):
            # Generate pose for this frame
            pose = await self._generate_frame_pose(
                reference_pose, 
                frame_idx, 
                total_frames
            )
            pose_sequence.append(pose)
        
        return pose_sequence
    
    async def _extract_reference_pose(self, image: np.ndarray) -> Dict[str, Any]:
        """Extract reference pose from avatar image"""
        try:
            # Use MMPose to detect pose
            results = self.pose_model(image)
            
            # Extract keypoints
            if results and len(results) > 0:
                keypoints = results[0]['predictions'][0]['keypoints']
                return {
                    "keypoints": keypoints.tolist(),
                    "bbox": results[0]['predictions'][0]['bbox'].tolist()
                }
            else:
                # Return default pose if no pose detected
                return self._get_default_pose()
                
        except Exception as e:
            logger.warning(f"Could not extract pose from image: {str(e)}")
            return self._get_default_pose()
    
    async def _generate_frame_pose(
        self, 
        reference_pose: Dict[str, Any], 
        frame_idx: int, 
        total_frames: int
    ) -> Dict[str, Any]:
        """Generate pose for a specific frame"""
        
        # Simple motion generation - add subtle variations
        keypoints = np.array(reference_pose["keypoints"])
        
        # Add breathing motion (subtle vertical movement)
        breathing_offset = 2 * np.sin(frame_idx * 0.1) * 0.5
        
        # Add slight arm movement
        arm_offset = np.sin(frame_idx * 0.05) * 1.0
        
        # Apply offsets to keypoints
        modified_keypoints = keypoints.copy()
        
        # Apply breathing to torso keypoints (indices 5, 6, 11, 12)
        torso_indices = [5, 6, 11, 12]
        for idx in torso_indices:
            if idx < len(modified_keypoints):
                modified_keypoints[idx][1] += breathing_offset
        
        # Apply arm movement to arm keypoints (indices 5, 6, 7, 8, 9, 10)
        arm_indices = [5, 6, 7, 8, 9, 10]
        for idx in arm_indices:
            if idx < len(modified_keypoints):
                modified_keypoints[idx][0] += arm_offset * 0.5
        
        return {
            "keypoints": modified_keypoints.tolist(),
            "bbox": reference_pose["bbox"],
            "frame_idx": frame_idx,
            "timestamp": frame_idx / 25.0  # Assuming 25 FPS
        }
    
    def _get_default_pose(self) -> Dict[str, Any]:
        """Get default pose when no pose is detected"""
        # COCO pose format with 17 keypoints
        default_keypoints = [
            [0, 0, 0],  # nose
            [0, 0, 0],  # left_eye
            [0, 0, 0],  # right_eye
            [0, 0, 0],  # left_ear
            [0, 0, 0],  # right_ear
            [0, 0, 0],  # left_shoulder
            [0, 0, 0],  # right_shoulder
            [0, 0, 0],  # left_elbow
            [0, 0, 0],  # right_elbow
            [0, 0, 0],  # left_wrist
            [0, 0, 0],  # right_wrist
            [0, 0, 0],  # left_hip
            [0, 0, 0],  # right_hip
            [0, 0, 0],  # left_knee
            [0, 0, 0],  # right_knee
            [0, 0, 0],  # left_ankle
            [0, 0, 0],  # right_ankle
        ]
        
        return {
            "keypoints": default_keypoints,
            "bbox": [0, 0, 100, 100]  # Default bounding box
        }
