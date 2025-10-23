#!/usr/bin/env python3
"""
AI Avatar POC Demo with Real Human Avatar - Fixed Version
=========================================================

This version uses a real human avatar image with simpler, working filters.
"""

import os
import sys
import subprocess
import logging
from pathlib import Path
import argparse

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class HumanAvatarPOC:
    """AI Avatar POC with real human avatar - Fixed version"""
    
    def __init__(self, output_dir="poc_output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.avatar_path = "/Users/swastikadalmia/Desktop/AI Projects/AI_Avatar/avatar.jpeg"
    
    def text_to_speech_espeak(self, text, output_path):
        """Convert text to speech using espeak with female voice"""
        logger.info(f"Converting text to speech using espeak with female voice: '{text[:50]}...'")
        
        try:
            # Try different female voices in order of preference
            female_voices = [
                ("en+f3", "Female voice 3"),
                ("en+f2", "Female voice 2"), 
                ("en+f1", "Female voice 1"),
                ("en-us+f3", "US Female voice 3"),
                ("en-us+f2", "US Female voice 2"),
                ("en-us+f1", "US Female voice 1")
            ]
            
            for voice_code, voice_name in female_voices:
                try:
                    logger.info(f"Trying {voice_name} ({voice_code})...")
                    cmd = [
                        "espeak",
                        "-s", "150",  # Speed
                        "-v", voice_code,  # Female voice
                        "-w", str(output_path),
                        text
                    ]
                    
                    subprocess.run(cmd, check=True, capture_output=True)
                    
                    if os.path.exists(output_path) and os.path.getsize(output_path) > 1000:
                        logger.info(f"✅ Speech generated with {voice_name}: {output_path}")
                        return str(output_path)
                        
                except subprocess.CalledProcessError:
                    logger.warning(f"Voice {voice_name} failed, trying next...")
                    continue
            
            # Fallback to default voice if all female voices fail
            logger.warning("All female voices failed, using default voice")
            cmd = [
                "espeak",
                "-s", "150",
                "-v", "en",
                "-w", str(output_path),
                text
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            
            if os.path.exists(output_path) and os.path.getsize(output_path) > 1000:
                logger.info(f"✅ Speech generated with default voice: {output_path}")
                return str(output_path)
            else:
                logger.error("❌ Speech generation failed")
                return None
                
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Failed to generate speech: {e.stderr.decode()}")
            return None
    
    def generate_speech(self, text, output_path):
        """Generate speech from text"""
        logger.info("Generating speech from text...")
        return self.text_to_speech_espeak(text, output_path)
    
    def create_talking_head_video(self, duration=5):
        """Create talking head video from avatar with simple animation"""
        logger.info("Creating talking head video...")
        
        if not os.path.exists(self.avatar_path):
            logger.error(f"❌ Avatar image not found: {self.avatar_path}")
            return None
        
        try:
            video_path = self.output_dir / "talking_head.mp4"
            
            # Create video with simple scaling and text overlay (no complex zoompan)
            cmd = [
                "ffmpeg",
                "-loop", "1",
                "-i", self.avatar_path,
                "-t", str(duration),
                "-vf", "scale=640:480:force_original_aspect_ratio=decrease,pad=640:480:(ow-iw)/2:(oh-ih)/2,drawtext=text='AI Avatar Speaking':fontsize=20:fontcolor=white:x=(w-text_w)/2:y=h-50:box=1:boxcolor=black@0.5",
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-y",
                str(video_path)
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"✅ Talking head video created: {video_path}")
            return str(video_path)
            
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Failed to create talking head: {e.stderr.decode()}")
            return None
    
    def create_background_video(self, duration=5):
        """Create professional background video"""
        logger.info("Creating background video...")
        
        try:
            video_path = self.output_dir / "background.mp4"
            
            # Create a professional background
            cmd = [
                "ffmpeg",
                "-f", "lavfi",
                "-i", f"color=c=0x1a1a2e:size=1280x720:duration={duration}",
                "-vf", "drawtext=text='AI Avatar Technology':fontsize=40:fontcolor=white:x=50:y=50",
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
        """Composite avatar video over background with audio"""
        logger.info("Compositing avatar video with background and audio...")
        
        try:
            output_path = self.output_dir / "final_human_avatar_demo.mp4"
            
            # Composite with proper positioning
            cmd = [
                "ffmpeg",
                "-i", background_path,
                "-i", foreground_path,
                "-i", audio_path,
                "-filter_complex", "[0:v][1:v]overlay=50:150[outv]",
                "-map", "[outv]",
                "-map", "2:a",
                "-c:v", "libx264",
                "-c:a", "aac",
                "-shortest",
                "-y",
                str(output_path)
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"✅ Final human avatar video created: {output_path}")
            return str(output_path)
            
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Failed to composite videos: {e.stderr.decode()}")
            return None
    
    def run_demo(self, text="Hello! I'm your AI Avatar. This technology can create realistic talking videos from any text script, making content creation faster and more cost-effective."):
        """Run the complete demo with human avatar"""
        logger.info("🚀 Starting AI Avatar POC Demo with Human Avatar")
        logger.info("=" * 60)
        
        # Check if avatar image exists
        if not os.path.exists(self.avatar_path):
            logger.error(f"❌ Avatar image not found: {self.avatar_path}")
            logger.error("Please make sure the avatar image exists at the specified path")
            return None
        
        logger.info(f"✅ Using avatar image: {self.avatar_path}")
        
        # Step 1: Generate speech from text
        logger.info("Step 1: Converting text to speech")
        audio_path = self.output_dir / "speech_audio.wav"
        speech_file = self.generate_speech(text, str(audio_path))
        
        if not speech_file:
            logger.error("❌ Failed to generate speech")
            return None
        
        # Get audio duration
        try:
            cmd = ["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", speech_file]
            result = subprocess.run(cmd, capture_output=True, text=True)
            duration = float(result.stdout.strip()) if result.stdout.strip() else 5.0
            logger.info(f"Audio duration: {duration:.1f} seconds")
        except:
            duration = 5.0
        
        # Step 2: Create talking head video from avatar
        logger.info("Step 2: Creating talking head video from avatar image")
        talking_head_path = self.create_talking_head_video(duration=duration)
        
        # Step 3: Create background video
        logger.info("Step 3: Creating professional background")
        background_path = self.create_background_video(duration=duration)
        
        if not all([talking_head_path, background_path]):
            logger.error("❌ Failed to create required videos")
            return None
        
        # Step 4: Composite everything
        logger.info("Step 4: Compositing final video with human avatar")
        final_path = self.composite_videos(talking_head_path, background_path, speech_file)
        
        if final_path:
            logger.info("\n" + "=" * 60)
            logger.info("🎉 Human Avatar Demo Complete!")
            logger.info(f"👤 Avatar used: {self.avatar_path}")
            logger.info(f"📝 Text processed: {text[:50]}...")
            logger.info(f"🎬 Final video: {final_path}")
            logger.info(f"🔊 Speech audio: {speech_file}")
            logger.info("📁 Check poc_output/ directory for all files")
        
        return final_path


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="AI Avatar POC Demo with Human Avatar")
    parser.add_argument("--text", type=str, 
                       default="Hello! I'm your AI Avatar. This technology can create realistic talking videos from any text script, making content creation faster and more cost-effective.",
                       help="Text to convert to speech")
    parser.add_argument("--output-dir", type=str, default="poc_output",
                       help="Output directory for generated files")
    parser.add_argument("--avatar", type=str, 
                       default="/Users/swastikadalmia/Desktop/AI Projects/AI_Avatar/avatar.jpeg",
                       help="Path to avatar image")
    
    args = parser.parse_args()
    
    poc = HumanAvatarPOC(args.output_dir)
    poc.avatar_path = args.avatar  # Update avatar path
    
    final_video = poc.run_demo(args.text)
    
    if final_video:
        print(f"\n🎬 Human Avatar demo video created: {final_video}")
        print("👤 The video now features your human avatar!")
        print("🎤 With real speech from your text!")
        print("You can now show this impressive demo to your client!")
    else:
        print("\n❌ Demo failed. Check the logs above.")


if __name__ == "__main__":
    main()
