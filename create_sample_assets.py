#!/usr/bin/env python3
"""
Sample Asset Generator for POC Demo
===================================

Creates sample images and videos for the AI Avatar POC demonstration.
"""

import os
import subprocess
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_sample_avatar_image():
    """Create a sample avatar image"""
    logger.info("🎨 Creating sample avatar image...")
    
    try:
        output_path = "poc_output/sample_avatar.jpg"
        
        # Create a simple avatar using FFmpeg
        cmd = [
            "ffmpeg",
            "-f", "lavfi",
            "-i", "color=c=lightblue:size=640x480:duration=1",
            "-vf", "drawtext=text='AI Avatar':fontsize=40:fontcolor=darkblue:x=(w-text_w)/2:y=(h-text_h)/2-50,drawtext=text='Demo':fontsize=30:fontcolor=darkblue:x=(w-text_w)/2:y=(h-text_h)/2+20",
            "-frames:v", "1",
            "-y",
            output_path
        ]
        
        subprocess.run(cmd, check=True, capture_output=True)
        logger.info(f"✅ Sample avatar created: {output_path}")
        return output_path
        
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ Failed to create avatar image: {e.stderr.decode()}")
        return None


def create_sample_background_video():
    """Create a sample background video"""
    logger.info("🎬 Creating sample background video...")
    
    try:
        output_path = "poc_output/sample_background.mp4"
        
        cmd = [
            "ffmpeg",
            "-f", "lavfi",
            "-i", "color=c=forestgreen:size=1280x720:duration=10",
            "-vf", "drawtext=text='Professional Background':fontsize=50:fontcolor=white:x=50:y=50",
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-y",
            output_path
        ]
        
        subprocess.run(cmd, check=True, capture_output=True)
        logger.info(f"✅ Sample background created: {output_path}")
        return output_path
        
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ Failed to create background video: {e.stderr.decode()}")
        return None


def create_sample_talking_head():
    """Create a sample talking head video"""
    logger.info("👤 Creating sample talking head video...")
    
    try:
        output_path = "poc_output/sample_talking_head.mp4"
        
        cmd = [
            "ffmpeg",
            "-f", "lavfi",
            "-i", "color=c=lightcoral:size=640x480:duration=10",
            "-vf", "drawtext=text='Talking Head':fontsize=35:fontcolor=white:x=(w-text_w)/2:y=(h-text_h)/2",
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-y",
            output_path
        ]
        
        subprocess.run(cmd, check=True, capture_output=True)
        logger.info(f"✅ Sample talking head created: {output_path}")
        return output_path
        
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ Failed to create talking head: {e.stderr.decode()}")
        return None


def create_sample_logo():
    """Create a sample logo image"""
    logger.info("🏷️ Creating sample logo...")
    
    try:
        output_path = "poc_output/sample_logo.png"
        
        cmd = [
            "ffmpeg",
            "-f", "lavfi",
            "-i", "color=c=gold:size=200x100:duration=1",
            "-vf", "drawtext=text='LOGO':fontsize=30:fontcolor=darkblue:x=(w-text_w)/2:y=(h-text_h)/2",
            "-frames:v", "1",
            "-y",
            output_path
        ]
        
        subprocess.run(cmd, check=True, capture_output=True)
        logger.info(f"✅ Sample logo created: {output_path}")
        return output_path
        
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ Failed to create logo: {e.stderr.decode()}")
        return None


def main():
    """Create all sample assets"""
    logger.info("🎨 Creating sample assets for POC demo...")
    
    # Create output directory
    Path("poc_output").mkdir(exist_ok=True)
    
    # Create all sample assets
    assets = [
        create_sample_avatar_image(),
        create_sample_background_video(),
        create_sample_talking_head(),
        create_sample_logo()
    ]
    
    # Summary
    successful_assets = [asset for asset in assets if asset is not None]
    
    logger.info("\n" + "=" * 50)
    logger.info(f"🎉 Created {len(successful_assets)} sample assets")
    logger.info("📁 All assets saved to: poc_output/")
    
    for asset in successful_assets:
        logger.info(f"  ✅ {asset}")


if __name__ == "__main__":
    main()
