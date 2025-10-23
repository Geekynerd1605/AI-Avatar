#!/usr/bin/env python3
"""
Model download script for AI Avatar system
Downloads all required models and checkpoints
"""

import os
import sys
import requests
import zipfile
import tarfile
from pathlib import Path
from tqdm import tqdm
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelDownloader:
    """Downloads and manages AI models"""
    
    def __init__(self):
        self.models_dir = Path("data/models")
        self.models_dir.mkdir(parents=True, exist_ok=True)
        
        # Model URLs and info
        self.models = {
            "wav2lip": {
                "url": "https://github.com/Rudrabha/Wav2Lip/releases/download/v1.0/wav2lip_gan.pth",
                "filename": "wav2lip_gan.pth",
                "description": "Wav2Lip model for lip synchronization"
            },
            "rvm": {
                "url": "https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3.pth",
                "filename": "rvm_mobilenetv3.pth",
                "description": "Robust Video Matting model"
            },
            "pose_checkpoint": {
                "url": "https://download.openmmlab.com/mmpose/top_down/hrnet/hrnet_w48_coco_256x192-b9e0b3ab_20200708.pth",
                "filename": "hrnet_w48_coco_256x192-b9e0b3ab_20200708.pth",
                "description": "HRNet pose estimation checkpoint"
            }
        }
    
    def download_file(self, url: str, filename: str, description: str = ""):
        """Download a file with progress bar"""
        filepath = self.models_dir / filename
        
        if filepath.exists():
            logger.info(f"✓ {description or filename} already exists")
            return str(filepath)
        
        logger.info(f"Downloading {description or filename}...")
        
        try:
            response = requests.get(url, stream=True)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            
            with open(filepath, 'wb') as f:
                with tqdm(total=total_size, unit='B', unit_scale=True, desc=filename) as pbar:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            pbar.update(len(chunk))
            
            logger.info(f"✓ Downloaded {filename}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"✗ Failed to download {filename}: {str(e)}")
            if filepath.exists():
                filepath.unlink()
            raise
    
    def download_huggingface_model(self, model_id: str, local_dir: str):
        """Download Hugging Face model"""
        try:
            from huggingface_hub import snapshot_download
            
            local_path = self.models_dir / local_dir
            local_path.mkdir(parents=True, exist_ok=True)
            
            if (local_path / "config.json").exists():
                logger.info(f"✓ {model_id} already exists")
                return str(local_path)
            
            logger.info(f"Downloading Hugging Face model: {model_id}")
            
            snapshot_download(
                repo_id=model_id,
                local_dir=str(local_path),
                local_dir_use_symlinks=False
            )
            
            logger.info(f"✓ Downloaded {model_id}")
            return str(local_path)
            
        except ImportError:
            logger.warning("huggingface_hub not installed, skipping Hugging Face models")
            return None
        except Exception as e:
            logger.error(f"✗ Failed to download {model_id}: {str(e)}")
            return None
    
    def download_all_models(self):
        """Download all required models"""
        logger.info("Starting model download...")
        
        # Download individual model files
        for model_name, model_info in self.models.items():
            try:
                self.download_file(
                    model_info["url"],
                    model_info["filename"],
                    model_info["description"]
                )
            except Exception as e:
                logger.error(f"Failed to download {model_name}: {str(e)}")
                continue
        
        # Download Hugging Face models
        hf_models = {
            "runwayml/stable-diffusion-v1-5": "stable-diffusion-v1-5",
            "lllyasviel/sd-controlnet-openpose": "controlnet-openpose",
            "h94/IP-Adapter": "ip-adapter",
            "guoyww/animatediff-motion-adapter-v1-5-2": "animatediff-motion-adapter"
        }
        
        for model_id, local_dir in hf_models.items():
            self.download_huggingface_model(model_id, local_dir)
        
        logger.info("Model download completed!")
    
    def verify_models(self):
        """Verify that all required models are present"""
        logger.info("Verifying models...")
        
        missing_models = []
        
        # Check individual files
        for model_name, model_info in self.models.items():
            filepath = self.models_dir / model_info["filename"]
            if not filepath.exists():
                missing_models.append(model_info["filename"])
            else:
                logger.info(f"✓ {model_info['filename']}")
        
        # Check Hugging Face models
        hf_models = [
            "stable-diffusion-v1-5",
            "controlnet-openpose", 
            "ip-adapter",
            "animatediff-motion-adapter"
        ]
        
        for model_dir in hf_models:
            model_path = self.models_dir / model_dir
            if not model_path.exists() or not (model_path / "config.json").exists():
                missing_models.append(model_dir)
            else:
                logger.info(f"✓ {model_dir}")
        
        if missing_models:
            logger.warning(f"Missing models: {', '.join(missing_models)}")
            return False
        else:
            logger.info("All models verified successfully!")
            return True
    
    def get_model_info(self):
        """Get information about downloaded models"""
        logger.info("Model Information:")
        logger.info(f"Models directory: {self.models_dir}")
        
        total_size = 0
        model_count = 0
        
        for file_path in self.models_dir.rglob("*"):
            if file_path.is_file():
                size = file_path.stat().st_size
                total_size += size
                model_count += 1
        
        logger.info(f"Total models: {model_count}")
        logger.info(f"Total size: {total_size / (1024**3):.2f} GB")


def main():
    """Main function"""
    downloader = ModelDownloader()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "download":
            downloader.download_all_models()
        elif command == "verify":
            downloader.verify_models()
        elif command == "info":
            downloader.get_model_info()
        else:
            print("Usage: python download_models.py [download|verify|info]")
    else:
        # Default: download all models
        downloader.download_all_models()
        downloader.verify_models()
        downloader.get_model_info()


if __name__ == "__main__":
    main()
