#!/usr/bin/env python3
"""
Setup script for AI Avatar system
Creates necessary directories and initializes the system
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SystemSetup:
    """System setup and initialization"""
    
    def __init__(self):
        self.project_root = Path.cwd()
        self.required_dirs = [
            "data",
            "data/uploads",
            "data/models", 
            "data/temp",
            "data/outputs",
            "data/certs",
            "logs"
        ]
    
    def create_directories(self):
        """Create all required directories"""
        logger.info("Creating directories...")
        
        for dir_path in self.required_dirs:
            full_path = self.project_root / dir_path
            full_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"✓ Created directory: {dir_path}")
    
    def create_env_file(self):
        """Create .env file from template"""
        env_file = self.project_root / ".env"
        env_example = self.project_root / "env.example"
        
        if env_file.exists():
            logger.info("✓ .env file already exists")
            return
        
        if env_example.exists():
            shutil.copy(env_example, env_file)
            logger.info("✓ Created .env file from template")
        else:
            logger.warning("env.example not found, creating basic .env file")
            self._create_basic_env()
    
    def _create_basic_env(self):
        """Create basic .env file"""
        env_content = """# AI Avatar System Configuration
APP_NAME=AI Avatar Streaming System
DEBUG=false
LOG_LEVEL=INFO

# Server
HOST=0.0.0.0
PORT=8000

# Database
DATABASE_URL=sqlite:///./data/avatar_sessions.db

# File Storage
UPLOAD_DIR=./data/uploads
MODELS_DIR=./data/models
TEMP_DIR=./data/temp
OUTPUT_DIR=./data/outputs

# GPU
CUDA_VISIBLE_DEVICES=0
TORCH_DEVICE=cuda

# Models
TTS_MODEL_NAME=tts_models/en/ljspeech/tacotron2-DDC
DIFFUSION_MODEL_ID=runwayml/stable-diffusion-v1-5
ANIMATEDIFF_MODEL_ID=guoyww/animatediff-motion-adapter-v1-5-2
CONTROLNET_MODEL_ID=lllyasviel/sd-controlnet-openpose
IP_ADAPTER_MODEL_ID=h94/IP-Adapter

# Streaming
RTMP_ENABLED=true
RTMP_SERVER_URL=rtmp://localhost:1935/live
WEBRTC_ENABLED=true
"""
        
        env_file = self.project_root / ".env"
        with open(env_file, "w") as f:
            f.write(env_content)
        
        logger.info("✓ Created basic .env file")
    
    def check_dependencies(self):
        """Check if required dependencies are installed"""
        logger.info("Checking dependencies...")
        
        required_packages = [
            "torch",
            "torchvision", 
            "torchaudio",
            "transformers",
            "diffusers",
            "fastapi",
            "uvicorn",
            "opencv-python",
            "Pillow",
            "numpy",
            "requests"
        ]
        
        missing_packages = []
        
        for package in required_packages:
            try:
                __import__(package.replace("-", "_"))
                logger.info(f"✓ {package}")
            except ImportError:
                missing_packages.append(package)
                logger.warning(f"✗ {package}")
        
        if missing_packages:
            logger.error(f"Missing packages: {', '.join(missing_packages)}")
            logger.error("Please install missing packages with: pip install -r requirements.txt")
            return False
        
        logger.info("All dependencies are installed!")
        return True
    
    def check_gpu(self):
        """Check GPU availability"""
        logger.info("Checking GPU availability...")
        
        try:
            import torch
            if torch.cuda.is_available():
                gpu_count = torch.cuda.device_count()
                gpu_name = torch.cuda.get_device_name(0)
                logger.info(f"✓ CUDA available: {gpu_count} GPU(s)")
                logger.info(f"✓ GPU: {gpu_name}")
                return True
            else:
                logger.warning("✗ CUDA not available, will use CPU")
                return False
        except ImportError:
            logger.warning("✗ PyTorch not installed")
            return False
    
    def generate_ssl_certs(self):
        """Generate self-signed SSL certificates for WebRTC"""
        cert_dir = self.project_root / "data" / "certs"
        cert_file = cert_dir / "cert.pem"
        key_file = cert_dir / "key.pem"
        
        if cert_file.exists() and key_file.exists():
            logger.info("✓ SSL certificates already exist")
            return
        
        logger.info("Generating SSL certificates...")
        
        try:
            # Generate self-signed certificate
            subprocess.run([
                "openssl", "req", "-x509", "-newkey", "rsa:4096",
                "-keyout", str(key_file),
                "-out", str(cert_file),
                "-days", "365", "-nodes",
                "-subj", "/C=US/ST=State/L=City/O=Organization/CN=localhost"
            ], check=True, capture_output=True)
            
            logger.info("✓ SSL certificates generated")
            
        except subprocess.CalledProcessError as e:
            logger.error(f"✗ Failed to generate SSL certificates: {e}")
            logger.error("You may need to install OpenSSL or generate certificates manually")
        except FileNotFoundError:
            logger.error("✗ OpenSSL not found")
            logger.error("Please install OpenSSL or generate certificates manually")
    
    def setup_database(self):
        """Initialize database"""
        logger.info("Setting up database...")
        
        db_path = self.project_root / "data" / "avatar_sessions.db"
        
        if db_path.exists():
            logger.info("✓ Database already exists")
            return
        
        try:
            import sqlite3
            
            # Create database and tables
            conn = sqlite3.connect(str(db_path))
            cursor = conn.cursor()
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    script TEXT NOT NULL,
                    avatar_path TEXT NOT NULL,
                    background_path TEXT NOT NULL,
                    logo_path TEXT,
                    status TEXT NOT NULL,
                    progress REAL DEFAULT 0.0,
                    current_step TEXT DEFAULT 'idle',
                    error TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.commit()
            conn.close()
            
            logger.info("✓ Database initialized")
            
        except Exception as e:
            logger.error(f"✗ Failed to setup database: {e}")
    
    def run_setup(self):
        """Run complete setup"""
        logger.info("Starting AI Avatar system setup...")
        
        # Create directories
        self.create_directories()
        
        # Create .env file
        self.create_env_file()
        
        # Check dependencies
        if not self.check_dependencies():
            logger.error("Setup failed: Missing dependencies")
            return False
        
        # Check GPU
        self.check_gpu()
        
        # Generate SSL certificates
        self.generate_ssl_certs()
        
        # Setup database
        self.setup_database()
        
        logger.info("✓ Setup completed successfully!")
        logger.info("Next steps:")
        logger.info("1. Download models: python scripts/download_models.py")
        logger.info("2. Start the system: python main.py")
        
        return True


def main():
    """Main function"""
    setup = SystemSetup()
    
    if len(sys.argv) > 1 and sys.argv[1] == "--force":
        logger.info("Running setup with --force flag")
    
    success = setup.run_setup()
    
    if not success:
        sys.exit(1)


if __name__ == "__main__":
    main()
