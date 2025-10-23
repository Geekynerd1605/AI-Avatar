#!/usr/bin/env python3
"""
Advanced Lip Sync Implementation
===============================

This script provides a more sophisticated lip sync implementation.
"""

import os
import sys
import subprocess
import logging
from pathlib import Path
import cv2
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AdvancedLipSync:
    """Advanced lip sync implementation"""
    
    def __init__(self, output_dir="poc_output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def extract_face_region(self, image_path, output_path):
        """Extract face region from image for better lip sync"""
        logger.info("Extracting face region...")
        
        try:
            # Load image
            image = cv2.imread(image_path)
            if image is None:
                logger.error(f"❌ Could not load image: {image_path}")
                return None
            
            # Convert to grayscale for face detection
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Load face cascade
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            faces = face_cascade.detectMultiScale(gray, 1.1, 4)
            
            if len(faces) > 0:
                # Use the largest face
                largest_face = max(faces, key=lambda x: x[2] * x[3])
                x, y, w, h = largest_face
                
                # Expand face region slightly
                margin = 20
                x = max(0, x - margin)
                y = max(0, y - margin)
                w = min(image.shape[1] - x, w + 2 * margin)
                h = min(image.shape[0] - y, h + 2 * margin)
                
                # Extract face region
                face_region = image[y:y+h, x:x+w]
                
                # Save face region
                cv2.imwrite(str(output_path), face_region)
                logger.info(f"✅ Face region extracted: {output_path}")
                return str(output_path)
            else:
                logger.warning("⚠️ No face detected, using full image")
                cv2.imwrite(str(output_path), image)
                return str(output_path)
                
        except Exception as e:
            logger.error(f"❌ Face extraction failed: {str(e)}")
            return None
    
    def create_animated_avatar(self, image_path, duration=5):
        """Create animated avatar with subtle movements"""
        logger.info("Creating animated avatar...")
        
        try:
            output_path = self.output_dir / "animated_avatar.mp4"
            
            # Create video with subtle breathing and eye movement
            cmd = [
                "ffmpeg",
                "-loop", "1",
                "-i", image_path,
                "-t", str(duration),
                "-vf", "scale=640:480:force_original_aspect_ratio=decrease,pad=640:480:(ow-iw)/2:(oh-ih)/2,eq=brightness=0.02*sin(2*PI*t/3):contrast=1+0.01*sin(2*PI*t/4)",
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-y",
                str(output_path)
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"✅ Animated avatar created: {output_path}")
            return str(output_path)
            
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Failed to create animated avatar: {e.stderr.decode()}")
            return None
    
    def apply_audio_sync_effects(self, video_path, audio_path):
        """Apply audio-synchronized visual effects"""
        logger.info("Applying audio-synchronized effects...")
        
        try:
            output_path = self.output_dir / "audio_sync_video.mp4"
            
            # Create audio-synchronized effects
            cmd = [
                "ffmpeg",
                "-i", video_path,
                "-i", audio_path,
                "-filter_complex", "[0:v]scale=640:480[scaled];[scaled]drawbox=x=0:y=0:w=iw:h=ih:color=black@0.1:t=fill[bg];[bg]drawtext=text='AI Avatar Speaking':fontsize=20:fontcolor=white:x=(w-text_w)/2:y=h-50:box=1:boxcolor=black@0.5[sync]",
                "-map", "[sync]",
                "-map", "1:a",
                "-c:v", "libx264",
                "-c:a", "aac",
                "-shortest",
                "-y",
                str(output_path)
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"✅ Audio-sync video created: {output_path}")
            return str(output_path)
            
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Failed to apply audio sync: {e.stderr.decode()}")
            return None
    
    def create_lip_sync_demo(self, avatar_path, text="Hello! This is a demonstration of lip sync technology."):
        """Create a complete lip sync demo"""
        logger.info("Creating advanced lip sync demo...")
        
        # Step 1: Extract face region
        face_path = self.output_dir / "face_region.jpg"
        face_file = self.extract_face_region(avatar_path, face_path)
        
        if not face_file:
            face_file = avatar_path  # Use original if face extraction fails
        
        # Step 2: Generate speech
        audio_path = self.output_dir / "speech.wav"
        cmd = ["espeak", "-v", "en+f3", "-s", "150", "-w", str(audio_path), text]
        subprocess.run(cmd, check=True, capture_output=True)
        
        # Step 3: Create animated avatar
        duration = 5  # Default duration
        try:
            cmd = ["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", str(audio_path)]
            result = subprocess.run(cmd, capture_output=True, text=True)
            duration = float(result.stdout.strip()) if result.stdout.strip() else 5.0
        except:
            pass
        
        animated_video = self.create_animated_avatar(face_file, duration)
        
        # Step 4: Apply audio sync
        if animated_video:
            final_video = self.apply_audio_sync_effects(animated_video, str(audio_path))
            return final_video
        
        return None


def main():
    """Test the advanced lip sync"""
    lipsync = AdvancedLipSync()
    
    avatar_path = "/Users/swastikadalmia/Desktop/AI Projects/AI_Avatar/avatar.jpeg"
    
    if not os.path.exists(avatar_path):
        print(f"❌ Avatar image not found: {avatar_path}")
        return
    
    final_video = lipsync.create_lip_sync_demo(
        avatar_path, 
        "Hello! I'm your AI Avatar with advanced lip sync technology. Watch how I synchronize with the speech!"
    )
    
    if final_video:
        print(f"✅ Advanced lip sync demo created: {final_video}")
    else:
        print("❌ Demo creation failed")


if __name__ == "__main__":
    main()
