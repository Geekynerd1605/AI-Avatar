#!/usr/bin/env python3
"""
Quick POC Setup Script
======================

Sets up the AI Avatar POC demo environment quickly.
"""

import os
import sys
import subprocess
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def run_command(cmd, description):
    """Run a command and log the result"""
    logger.info(f"🔄 {description}")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        logger.info(f"✅ {description} - Success")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ {description} - Failed: {e.stderr}")
        return False


def main():
    """Main setup function"""
    logger.info("🚀 Setting up AI Avatar POC Demo")
    logger.info("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 8):
        logger.error("❌ Python 3.8+ required")
        sys.exit(1)
    
    logger.info(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} detected")
    
    # Create virtual environment
    if not Path("poc_venv").exists():
        logger.info("📦 Creating virtual environment...")
        run_command("python3 -m venv poc_venv", "Virtual environment creation")
    
    # Determine activation command based on OS
    if os.name == 'nt':  # Windows
        activate_cmd = "poc_venv\\Scripts\\activate"
        pip_cmd = "poc_venv\\Scripts\\pip"
    else:  # Unix/Linux/macOS
        activate_cmd = "source poc_venv/bin/activate"
        pip_cmd = "poc_venv/bin/pip"
    
    # Install requirements
    logger.info("📦 Installing requirements...")
    run_command(f"{pip_cmd} install --upgrade pip", "Pip upgrade")
    run_command(f"{pip_cmd} install -r requirements-poc.txt", "Requirements installation")
    
    # Check FFmpeg
    logger.info("🎬 Checking FFmpeg...")
    if not run_command("ffmpeg -version", "FFmpeg check"):
        logger.warning("⚠️ FFmpeg not found. Please install FFmpeg:")
        logger.warning("  macOS: brew install ffmpeg")
        logger.warning("  Ubuntu: sudo apt install ffmpeg")
        logger.warning("  Windows: Download from https://ffmpeg.org/")
    
    # Create output directory
    Path("poc_output").mkdir(exist_ok=True)
    logger.info("📁 Created poc_output directory")
    
    # Test installation
    logger.info("🧪 Testing installation...")
    test_script = """
import torch
import cv2
import PIL
import TTS
import librosa
import soundfile
print("✅ All packages imported successfully")
print(f"PyTorch version: {torch.__version__}")
print(f"MPS available: {torch.backends.mps.is_available() if hasattr(torch.backends, 'mps') else 'N/A'}")
"""
    
    with open("test_imports.py", "w") as f:
        f.write(test_script)
    
    if run_command(f"{pip_cmd} run python test_imports.py", "Package test"):
        logger.info("✅ All packages working correctly")
    else:
        logger.error("❌ Package test failed")
    
    # Cleanup
    Path("test_imports.py").unlink(missing_ok=True)
    
    logger.info("\n" + "=" * 50)
    logger.info("🎉 POC Setup Complete!")
    logger.info("\n📋 Next steps:")
    logger.info("1. Activate virtual environment:")
    if os.name == 'nt':
        logger.info("   poc_venv\\Scripts\\activate")
    else:
        logger.info("   source poc_venv/bin/activate")
    logger.info("2. Run the demo:")
    logger.info("   python poc_demo.py")
    logger.info("3. Customize the demo:")
    logger.info("   python poc_demo.py --text 'Your custom text here'")


if __name__ == "__main__":
    main()
