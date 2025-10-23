#!/usr/bin/env python3
"""
Simplified POC Demo - No TTS Dependencies
=========================================

A minimal version that works without complex TTS dependencies.
"""

import os
import sys
import subprocess
import logging
from pathlib import Path
import numpy as np

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class SimpleAvatarPOC:
    """Simplified AI Avatar POC without TTS dependencies"""
    
    def __init__(self, output_dir="poc_output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def create_sample_audio(self, duration=5):
        """Create a sample audio file using FFmpeg"""
        logger.info("Creating sample audio...")
        
        try:
            audio_path = self.output_dir / "sample_audio.wav"
            
            # Generate a simple tone using FFmpeg
            cmd = [
                "ffmpeg",
                "-f", "lavfi",
                "-i", f"sine=frequency=440:duration={duration}",
                "-y",
                str(audio_path)
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"✅ Sample audio created: {audio_path}")
            return str(audio_path)
            
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Failed to create audio: {e.stderr.decode()}")
            return None
    
    def create_talking_head_video(self, duration=5):
        """Create a sample talking head video"""
        logger.info("Creating talking head video...")
        
        try:
            video_path = self.output_dir / "talking_head.mp4"
            
            cmd = [
                "ffmpeg",
                "-f", "lavfi",
                "-i", f"color=c=lightblue:size=640x480:duration={duration}",
                "-vf", "drawtext=text='AI Avatar':fontsize=40:fontcolor=darkblue:x=(w-text_w)/2:y=(h-text_h)/2",
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-y",
                str(video_path)
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"✅ Talking head video created: {video_path}")
            return str(video_path)
            
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Failed to create video: {e.stderr.decode()}")
            return None
    
    def create_background_video(self, duration=5):
        """Create background video"""
        logger.info("Creating background video...")
        
        try:
            video_path = self.output_dir / "background.mp4"
            
            cmd = [
                "ffmpeg",
                "-f", "lavfi",
                "-i", f"color=c=forestgreen:size=1280x720:duration={duration}",
                "-vf", "drawtext=text='Professional Background':fontsize=50:fontcolor=white:x=50:y=50",
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-y",
                str(video_path)
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"✅ Background video created: {video_path}")
            return str(video_path)
            
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Failed to create background: {e.stderr.decode()}")
            return None
    
    def composite_videos(self, foreground_path, background_path, audio_path):
        """Composite videos with audio"""
        logger.info("Compositing videos...")
        
        try:
            output_path = self.output_dir / "final_demo.mp4"
            
            cmd = [
                "ffmpeg",
                "-i", background_path,
                "-i", foreground_path,
                "-i", audio_path,
                "-filter_complex", "[0:v][1:v]overlay=0:0[outv]",
                "-map", "[outv]",
                "-map", "2:a",
                "-c:v", "libx264",
                "-c:a", "aac",
                "-shortest",
                "-y",
                str(output_path)
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"✅ Final video created: {output_path}")
            return str(output_path)
            
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Failed to composite videos: {e.stderr.decode()}")
            return None
    
    def run_demo(self):
        """Run the complete demo"""
        logger.info("🚀 Starting Simplified AI Avatar POC Demo")
        logger.info("=" * 50)
        
        # Step 1: Create sample audio
        logger.info("Step 1: Creating sample audio")
        audio_path = self.create_sample_audio(duration=5)
        
        # Step 2: Create talking head video
        logger.info("Step 2: Creating talking head video")
        talking_head_path = self.create_talking_head_video(duration=5)
        
        # Step 3: Create background video
        logger.info("Step 3: Creating background video")
        background_path = self.create_background_video(duration=5)
        
        if not all([audio_path, talking_head_path, background_path]):
            logger.error("❌ Failed to create required assets")
            return None
        
        # Step 4: Composite everything
        logger.info("Step 4: Compositing final video")
        final_path = self.composite_videos(talking_head_path, background_path, audio_path)
        
        if final_path:
            logger.info("\n" + "=" * 50)
            logger.info("🎉 Demo Complete!")
            logger.info(f"🎬 Final video: {final_path}")
            logger.info("📁 Check poc_output/ directory for all files")
        
        return final_path


def main():
    """Main function"""
    poc = SimpleAvatarPOC()
    final_video = poc.run_demo()
    
    if final_video:
        print(f"\n🎬 Demo video created: {final_video}")
        print("You can now show this to your client!")
    else:
        print("\n❌ Demo failed. Check the logs above.")


if __name__ == "__main__":
    main()
