from typing import Dict, Any, List
import asyncio
import logging
import os
import torch
import numpy as np
from PIL import Image
from diffusers import StableDiffusionPipeline, ControlNetModel, StableDiffusionControlNetPipeline
from diffusers import AnimateDiffPipeline, MotionAdapter
import cv2

logger = logging.getLogger(__name__)


class AvatarWorker:
    """Avatar generation worker using AnimateDiff + ControlNet"""
    
    def __init__(self):
        self.pipe = None
        self.controlnet = None
        self.motion_adapter = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
    
    async def initialize(self):
        """Initialize avatar generation models"""
        try:
            from config.settings import settings
            
            logger.info("Loading avatar generation models...")
            
            # Load ControlNet for pose control
            self.controlnet = ControlNetModel.from_pretrained(
                settings.controlnet_model_id,
                torch_dtype=torch.float16
            )
            
            # Load motion adapter for AnimateDiff
            self.motion_adapter = MotionAdapter.from_pretrained(
                settings.animatediff_model_id
            )
            
            # Load base diffusion pipeline
            self.pipe = StableDiffusionControlNetPipeline.from_pretrained(
                settings.diffusion_model_id,
                controlnet=self.controlnet,
                torch_dtype=torch.float16
            )
            
            # Add motion adapter
            self.pipe.load_motion_adapter(self.motion_adapter)
            
            # Move to device and enable optimizations
            self.pipe = self.pipe.to(self.device)
            
            if settings.enable_attention_slicing:
                self.pipe.enable_attention_slicing()
            
            if settings.enable_cpu_offload:
                self.pipe.enable_model_cpu_offload()
            
            logger.info("Avatar generation models loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading avatar models: {str(e)}")
            raise
    
    async def process(self, session_id: str, session_data: Dict[str, Any]):
        """Process avatar generation for a session"""
        try:
            if not self.pipe:
                await self.initialize()
            
            # Get pose sequence and avatar image
            pose_sequence = session_data["pose_sequence"]
            avatar_path = session_data["avatar_path"]
            
            # Load avatar image
            avatar_image = Image.open(avatar_path).convert("RGB")
            
            # Generate video frames
            video_frames = await self._generate_video_frames(
                session_id,
                avatar_image,
                pose_sequence
            )
            
            # Update session data
            session_data["video_frames"] = video_frames
            session_data["generated_frames"] = len(video_frames)
            
            logger.info(f"Avatar generation completed for session {session_id}")
            
        except Exception as e:
            logger.error(f"Error in avatar generation: {str(e)}")
            raise
    
    async def _generate_video_frames(
        self, 
        session_id: str, 
        avatar_image: Image.Image, 
        pose_sequence: List[Dict[str, Any]]
    ) -> List[np.ndarray]:
        """Generate video frames from pose sequence"""
        
        from config.settings import settings
        
        # Create output directory
        output_dir = os.path.join("data", "temp", session_id, "frames")
        os.makedirs(output_dir, exist_ok=True)
        
        video_frames = []
        chunk_size = 8  # Process in chunks for memory efficiency
        
        # Process pose sequence in chunks
        for chunk_start in range(0, len(pose_sequence), chunk_size):
            chunk_end = min(chunk_start + chunk_size, len(pose_sequence))
            chunk_poses = pose_sequence[chunk_start:chunk_end]
            
            logger.info(f"Processing chunk {chunk_start}-{chunk_end} of {len(pose_sequence)}")
            
            # Generate control images for this chunk
            control_images = await self._poses_to_control_images(chunk_poses)
            
            # Generate frames for this chunk
            chunk_frames = await self._generate_chunk_frames(
                avatar_image,
                control_images,
                chunk_start
            )
            
            video_frames.extend(chunk_frames)
            
            # Save frames to disk
            for i, frame in enumerate(chunk_frames):
                frame_path = os.path.join(output_dir, f"frame_{chunk_start + i:06d}.png")
                cv2.imwrite(frame_path, frame)
        
        return video_frames
    
    async def _poses_to_control_images(
        self, 
        poses: List[Dict[str, Any]]
    ) -> List[Image.Image]:
        """Convert pose keypoints to ControlNet control images"""
        control_images = []
        
        for pose in poses:
            # Create pose visualization
            pose_image = await self._draw_pose_skeleton(pose)
            control_images.append(pose_image)
        
        return control_images
    
    async def _draw_pose_skeleton(self, pose: Dict[str, Any]) -> Image.Image:
        """Draw pose skeleton for ControlNet"""
        # Create blank image
        img = np.zeros((512, 512, 3), dtype=np.uint8)
        
        keypoints = np.array(pose["keypoints"])
        
        # COCO pose connections
        connections = [
            (0, 1), (0, 2), (1, 3), (2, 4),  # head
            (5, 6), (5, 7), (7, 9), (6, 8), (8, 10),  # arms
            (5, 11), (6, 12), (11, 12),  # torso
            (11, 13), (13, 15), (12, 14), (14, 16)  # legs
        ]
        
        # Draw connections
        for start_idx, end_idx in connections:
            if (start_idx < len(keypoints) and end_idx < len(keypoints) and
                keypoints[start_idx][2] > 0 and keypoints[end_idx][2] > 0):
                
                start_point = (int(keypoints[start_idx][0]), int(keypoints[start_idx][1]))
                end_point = (int(keypoints[end_idx][0]), int(keypoints[end_idx][1]))
                
                cv2.line(img, start_point, end_point, (255, 255, 255), 2)
        
        # Draw keypoints
        for i, keypoint in enumerate(keypoints):
            if keypoint[2] > 0:  # visibility > 0
                point = (int(keypoint[0]), int(keypoint[1]))
                cv2.circle(img, point, 3, (255, 255, 255), -1)
        
        return Image.fromarray(img)
    
    async def _generate_chunk_frames(
        self, 
        avatar_image: Image.Image, 
        control_images: List[Image.Image],
        chunk_start: int
    ) -> List[np.ndarray]:
        """Generate frames for a chunk using diffusion"""
        
        from config.settings import settings
        
        # Prepare prompt
        prompt = "a person, full body, realistic, high quality, detailed"
        negative_prompt = "blurry, low quality, distorted, deformed"
        
        # Generate frames
        with torch.autocast(self.device):
            result = self.pipe(
                prompt=[prompt] * len(control_images),
                negative_prompt=[negative_prompt] * len(control_images),
                image=control_images,
                num_inference_steps=settings.num_inference_steps,
                guidance_scale=settings.guidance_scale,
                generator=torch.Generator(device=self.device).manual_seed(42)
            )
        
        # Convert to numpy arrays
        frames = []
        for image in result.images:
            frame = np.array(image)
            frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            frames.append(frame)
        
        return frames
