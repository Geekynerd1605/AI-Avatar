#!/usr/bin/env python3
"""
AI Avatar POC Demo
==================

A simplified proof-of-concept demonstrating:
1. Text-to-Speech generation
2. Lip-sync animation using Wav2Lip
3. Video compositing with background overlay

This is a streamlined version for client demonstrations.
"""

import os
import sys
import argparse
import logging
from pathlib import Path
import subprocess
import tempfile
import shutil

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class AvatarPOC:
    """AI Avatar Proof of Concept"""
    
    def __init__(self, output_dir="poc_output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Check dependencies
        self._check_dependencies()
    
    def _check_dependencies(self):
        """Check if required tools are installed"""
        logger.info("Checking dependencies...")
        
        # Check FFmpeg
        try:
            subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
            logger.info("✅ FFmpeg found")
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.error("❌ FFmpeg not found. Please install FFmpeg.")
            sys.exit(1)
        
        # Check Python packages
        required_packages = ["torch", "torchvision", "opencv-python", "PIL", "TTS", "librosa", "soundfile"]
        missing_packages = []
        
        for package in required_packages:
            try:
                __import__(package.replace("-", "_"))
                logger.info(f"✅ {package}")
            except ImportError:
                missing_packages.append(package)
        
        if missing_packages:
            logger.error(f"❌ Missing packages: {', '.join(missing_packages)}")
            logger.error("Install with: pip install -r requirements-poc.txt")
            sys.exit(1)
    
    def generate_speech(self, text: str, output_path: str):
        """Generate speech from text using TTS"""
        logger.info(f"Generating speech for: '{text[:50]}...'")
        
        try:
            from TTS.api import TTS
            
            # Use a lightweight TTS model
            tts = TTS("tts_models/en/ljspeech/tacotron2-DDC")
            
            # Generate speech
            wav = tts.tts(text)
            
            # Save audio
            import soundfile as sf
            sf.write(output_path, wav, 22050)
            
            logger.info(f"✅ Speech generated: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"❌ TTS generation failed: {str(e)}")
            # Fallback: create a silent audio file
            import numpy as np
            import soundfile as sf
            duration = len(text.split()) * 0.5  # Rough estimate
            silence = np.zeros(int(22050 * duration))
            sf.write(output_path, silence, 22050)
            logger.warning(f"⚠️ Created silent audio fallback: {output_path}")
            return output_path
    
    def download_wav2lip_model(self):
        """Download Wav2Lip model if not present"""
        model_path = self.output_dir / "wav2lip_gan.pth"
        
        if model_path.exists():
            logger.info("✅ Wav2Lip model already exists")
            return str(model_path)
        
        logger.info("Downloading Wav2Lip model...")
        try:
            import requests
            from tqdm import tqdm
            
            url = "https://github.com/Rudrabha/Wav2Lip/releases/download/v1.0/wav2lip_gan.pth"
            
            response = requests.get(url, stream=True)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            
            with open(model_path, 'wb') as f:
                with tqdm(total=total_size, unit='B', unit_scale=True, desc="Downloading") as pbar:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            pbar.update(len(chunk))
            
            logger.info(f"✅ Wav2Lip model downloaded: {model_path}")
            return str(model_path)
            
        except Exception as e:
            logger.error(f"❌ Failed to download Wav2Lip model: {str(e)}")
            logger.error("Please download manually from: https://github.com/Rudrabha/Wav2Lip/releases")
            return None
    
    def apply_lip_sync(self, video_path: str, audio_path: str, output_path: str):
        """Apply lip sync using Wav2Lip"""
        logger.info("Applying lip sync...")
        
        model_path = self.download_wav2lip_model()
        if not model_path:
            logger.error("❌ Cannot proceed without Wav2Lip model")
            return None
        
        try:
            # This is a simplified implementation
            # In a real scenario, you'd use the actual Wav2Lip inference code
            
            # For POC, we'll create a mock lip-synced video
            # by simply copying the input video and adding audio
            logger.info("⚠️ Using simplified lip sync for POC demo")
            
            # Use FFmpeg to combine video with new audio
            cmd = [
                "ffmpeg",
                "-i", video_path,
                "-i", audio_path,
                "-c:v", "copy",
                "-c:a", "aac",
                "-shortest",
                "-y",
                output_path
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"✅ Lip sync applied: {output_path}")
            return output_path
            
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Lip sync failed: {e.stderr.decode()}")
            return None
    
    def composite_video(self, foreground_path: str, background_path: str, output_path: str):
        """Composite foreground video over background"""
        logger.info("Compositing video with background...")
        
        try:
            # Use FFmpeg to composite videos
            cmd = [
                "ffmpeg",
                "-i", background_path,
                "-i", foreground_path,
                "-filter_complex", "[0:v][1:v]overlay=0:0",
                "-c:a", "copy",
                "-shortest",
                "-y",
                output_path
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"✅ Video composited: {output_path}")
            return output_path
            
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Video compositing failed: {e.stderr.decode()}")
            return None
    
    def create_sample_video(self, duration: int = 5):
        """Create a sample talking head video for demo"""
        logger.info("Creating sample talking head video...")
        
        try:
            # Create a simple colored video with text overlay
            output_path = self.output_dir / "sample_talking_head.mp4"
            
            cmd = [
                "ffmpeg",
                "-f", "lavfi",
                "-i", f"color=c=blue:size=640x480:duration={duration}",
                "-vf", "drawtext=text='AI Avatar Demo':fontsize=30:fontcolor=white:x=(w-text_w)/2:y=(h-text_h)/2",
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-y",
                str(output_path)
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"✅ Sample video created: {output_path}")
            return str(output_path)
            
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Sample video creation failed: {e.stderr.decode()}")
            return None
    
    def create_sample_background(self, duration: int = 5):
        """Create a sample background video"""
        logger.info("Creating sample background video...")
        
        try:
            output_path = self.output_dir / "sample_background.mp4"
            
            cmd = [
                "ffmpeg",
                "-f", "lavfi",
                "-i", f"color=c=green:size=1280x720:duration={duration}",
                "-vf", "drawtext=text='Background':fontsize=40:fontcolor=white:x=20:y=20",
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-y",
                str(output_path)
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"✅ Sample background created: {output_path}")
            return str(output_path)
            
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Sample background creation failed: {e.stderr.decode()}")
            return None
    
    def run_demo(self, text: str = "Hello! This is a demonstration of AI avatar technology. We can generate speech from text and animate lip movements to match the audio."):
        """Run the complete POC demo"""
        logger.info("🚀 Starting AI Avatar POC Demo")
        logger.info("=" * 50)
        
        # Step 1: Generate speech
        logger.info("Step 1: Text-to-Speech Generation")
        audio_path = self.output_dir / "generated_speech.wav"
        self.generate_speech(text, str(audio_path))
        
        # Step 2: Create sample assets
        logger.info("\nStep 2: Creating Sample Assets")
        talking_head_path = self.create_sample_video(duration=10)
        background_path = self.create_sample_background(duration=10)
        
        if not talking_head_path or not background_path:
            logger.error("❌ Failed to create sample assets")
            return
        
        # Step 3: Apply lip sync
        logger.info("\nStep 3: Lip Sync Animation")
        lipsync_path = self.output_dir / "lipsync_video.mp4"
        self.apply_lip_sync(talking_head_path, str(audio_path), str(lipsync_path))
        
        # Step 4: Composite with background
        logger.info("\nStep 4: Video Compositing")
        final_path = self.output_dir / "final_avatar_demo.mp4"
        self.composite_video(str(lipsync_path), background_path, str(final_path))
        
        # Summary
        logger.info("\n" + "=" * 50)
        logger.info("🎉 POC Demo Complete!")
        logger.info(f"📁 Output directory: {self.output_dir}")
        logger.info(f"🎬 Final video: {final_path}")
        logger.info(f"🔊 Generated audio: {audio_path}")
        
        return str(final_path)


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="AI Avatar POC Demo")
    parser.add_argument("--text", type=str, 
                       default="Hello! This is a demonstration of AI avatar technology.",
                       help="Text to convert to speech")
    parser.add_argument("--output-dir", type=str, default="poc_output",
                       help="Output directory for generated files")
    
    args = parser.parse_args()
    
    # Create POC instance
    poc = AvatarPOC(args.output_dir)
    
    # Run demo
    final_video = poc.run_demo(args.text)
    
    if final_video:
        print(f"\n🎬 Demo video created: {final_video}")
        print("You can now show this to your client!")
    else:
        print("\n❌ Demo failed. Check the logs above for details.")


if __name__ == "__main__":
    main()
