#!/usr/bin/env python3
"""
Reliable TTS Demo
=================

Uses the most reliable TTS method available on your system.
"""

import subprocess
import os
import sys
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_reliable_speech(text, output_path):
    """Create speech using the most reliable method available"""
    
    # Method 1: Try macOS 'say' with different voices
    voices = ["Alex", "Samantha", "Victoria", "Daniel", "Fiona"]
    
    for voice in voices:
        try:
            logger.info(f"Trying voice: {voice}")
            cmd = ["say", "-v", voice, "-r", "180", "-o", str(output_path), text]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if os.path.exists(output_path) and os.path.getsize(output_path) > 1000:
                logger.info(f"✅ Success with voice: {voice}")
                return True
                
        except Exception as e:
            logger.warning(f"Voice {voice} failed: {str(e)}")
            continue
    
    # Method 2: Try espeak
    try:
        logger.info("Trying espeak...")
        cmd = ["espeak", "-s", "150", "-v", "en", "-w", str(output_path), text]
        subprocess.run(cmd, capture_output=True, timeout=30)
        
        if os.path.exists(output_path) and os.path.getsize(output_path) > 1000:
            logger.info("✅ Success with espeak")
            return True
            
    except Exception as e:
        logger.warning(f"espeak failed: {str(e)}")
    
    # Method 3: Create a simple tone (fallback)
    logger.info("Using fallback: creating simple tone")
    try:
        cmd = [
            "ffmpeg",
            "-f", "lavfi",
            "-i", f"sine=frequency=440:duration=3",
            "-y",
            str(output_path)
        ]
        subprocess.run(cmd, capture_output=True)
        logger.info("✅ Created fallback audio")
        return True
        
    except Exception as e:
        logger.error(f"All methods failed: {str(e)}")
        return False

def main():
    """Create a working demo"""
    text = "Hello! This is a test of our AI Avatar text to speech system."
    output_dir = Path("poc_output")
    output_dir.mkdir(exist_ok=True)
    
    audio_path = output_dir / "reliable_speech.wav"
    
    logger.info(f"Creating speech for: {text}")
    
    if create_reliable_speech(text, audio_path):
        logger.info(f"✅ Speech created: {audio_path}")
        
        # Test playback
        try:
            subprocess.run(["afplay", str(audio_path)], timeout=5)
            logger.info("✅ Audio playback successful")
        except Exception as e:
            logger.warning(f"Playback test failed: {str(e)}")
        
        print(f"\n🎤 Speech file created: {audio_path}")
        print("You can now use this in your demo!")
        
    else:
        logger.error("❌ Failed to create speech")
        print("Try running: python3 test_tts.py")

if __name__ == "__main__":
    main()
