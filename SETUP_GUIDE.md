# AI Avatar System - Complete Setup & Run Guide

This guide will help you set up and run the AI Avatar streaming system from scratch.

## Prerequisites

### Hardware Requirements

**Minimum Requirements:**
- NVIDIA RTX 3080 (10GB VRAM) or equivalent
- 16GB RAM
- 8 CPU cores
- 50GB+ free storage space

**Recommended Requirements:**
- NVIDIA RTX 4090 (24GB VRAM) or A6000
- 32GB RAM
- 16 CPU cores
- 100GB+ free storage space

### Software Requirements

**Operating System:**
- Ubuntu 20.04+ (recommended)
- Windows 10/11 with WSL2
- macOS 12+ (with Apple Silicon)

**Required Software:**
- Python 3.10+
- CUDA Toolkit 11.8+ (for GPU acceleration)
- FFmpeg (for video processing)
- OpenSSL (for SSL certificates)

## Installation Steps

### 1. System Setup

#### Ubuntu/Debian:
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.10+
sudo apt install python3.10 python3.10-venv python3.10-dev

# Install CUDA Toolkit
wget https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2004/x86_64/cuda-ubuntu2004.pin
sudo mv cuda-ubuntu2004.pin /etc/apt/preferences.d/cuda-repository-pin-600
wget https://developer.download.nvidia.com/compute/cuda/12.0.0/local_installers/cuda-repository-ubuntu2004-12-0-local_12.0.0-525.60.13-1_amd64.deb
sudo dpkg -i cuda-repository-ubuntu2004-12-0-local_12.0.0-525.60.13-1_amd64.deb
sudo apt-key add /var/cuda-repository-ubuntu2004-12-0-local/7fa2af80.pub
sudo apt update
sudo apt install cuda

# Install FFmpeg
sudo apt install ffmpeg

# Install OpenSSL
sudo apt install openssl
```

#### Windows (with WSL2):
```bash
# In WSL2 Ubuntu terminal
sudo apt update && sudo apt upgrade -y
sudo apt install python3.10 python3.10-venv python3.10-dev ffmpeg openssl

# Install CUDA in WSL2 (follow NVIDIA's WSL2 CUDA guide)
```

#### macOS:
```bash
# Install Homebrew if not already installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python 3.10+
brew install python@3.10

# Install FFmpeg
brew install ffmpeg

# Install OpenSSL
brew install openssl
```

### 2. Project Setup

```bash
# Clone or navigate to the project directory
cd AI_Avatar

# Create virtual environment
python3.10 -m venv venv

# Activate virtual environment
# On Linux/macOS:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Upgrade pip
pip install --upgrade pip

# Install PyTorch with CUDA support
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Install other dependencies
pip install -r requirements.txt
```

### 3. System Initialization

```bash
# Run setup script
python scripts/setup.py

# This will:
# - Create necessary directories
# - Generate .env configuration file
# - Check dependencies
# - Generate SSL certificates
# - Initialize database
```

### 4. Model Download

```bash
# Download all required models (this may take 30-60 minutes)
python scripts/download_models.py

# Verify models are downloaded correctly
python scripts/download_models.py verify
```

### 5. Configuration

Edit the `.env` file to match your setup:

```bash
# Edit configuration
nano .env

# Key settings to review:
# - CUDA_VISIBLE_DEVICES (GPU device ID)
# - RTMP_SERVER_URL (your RTMP server)
# - WEBRTC_STUN_SERVERS (STUN servers)
# - MAX_SESSIONS (concurrent sessions)
```

## Running the System

### 1. Start the API Server

```bash
# Start the main API server
python main.py

# The API will be available at:
# http://localhost:8000
# API docs: http://localhost:8000/docs
```

### 2. Start Workers (in separate terminal)

```bash
# Start all processing workers
python workers/start_workers.py

# Workers will process:
# - Text-to-Speech
# - Motion generation
# - Avatar animation
# - Lip synchronization
# - Video matting
# - Compositing
```

### 3. Test the System

```bash
# Test API health
curl http://localhost:8000/health

# Create a test session
curl -X POST "http://localhost:8000/sessions" \
     -F "script=Hello world, this is a test of the AI avatar system" \
     -F "avatar=@test_avatar.jpg" \
     -F "background=@test_background.mp4" \
     -F "logo=@test_logo.png"
```

## Usage Examples

### 1. Create Avatar Session

```python
import requests

# Upload files and create session
files = {
    'script': 'Hello, welcome to our presentation!',
    'avatar': open('avatar.jpg', 'rb'),
    'background': open('background.mp4', 'rb'),
    'logo': open('logo.png', 'rb')
}

response = requests.post('http://localhost:8000/sessions', files=files)
session_data = response.json()
session_id = session_data['session_id']
```

### 2. Start Streaming

```python
# Start RTMP streaming
response = requests.post(f'http://localhost:8000/sessions/{session_id}/start?protocol=rtmp')
streaming_info = response.json()
rtmp_url = streaming_info['streaming_url']

# Start WebRTC streaming
response = requests.post(f'http://localhost:8000/sessions/{session_id}/start?protocol=webrtc')
streaming_info = response.json()
```

### 3. Monitor Session

```python
# Check session status
response = requests.get(f'http://localhost:8000/sessions/{session_id}/status')
status = response.json()

print(f"Status: {status['status']}")
print(f"Progress: {status['progress']}%")
print(f"Current Step: {status['current_step']}")
print(f"FPS: {status['fps']}")
print(f"Latency: {status['latency']}ms")
```

## RTMP Server Setup

### Option 1: NGINX RTMP Module

```bash
# Install NGINX with RTMP module
sudo apt install nginx libnginx-mod-rtmp

# Configure NGINX
sudo nano /etc/nginx/nginx.conf
```

Add to nginx.conf:
```nginx
rtmp {
    server {
        listen 1935;
        chunk_size 4096;
        
        application live {
            live on;
            record off;
        }
    }
}
```

```bash
# Restart NGINX
sudo systemctl restart nginx
```

### Option 2: Simple RTMP Server

```bash
# Install simple-rtmp-server
git clone https://github.com/arut/nginx-rtmp-module.git
# Follow installation instructions
```

## WebRTC Setup

### 1. Generate SSL Certificates

```bash
# Certificates are auto-generated by setup script
# Or generate manually:
openssl req -x509 -newkey rsa:4096 -keyout data/certs/key.pem -out data/certs/cert.pem -days 365 -nodes
```

### 2. Configure STUN/TURN Servers

Edit `.env`:
```bash
WEBRTC_STUN_SERVERS=stun:stun.l.google.com:19302,stun:stun1.l.google.com:19302
WEBRTC_TURN_SERVERS=turn:your-turn-server.com:3478
```

## Performance Optimization

### 1. GPU Memory Optimization

```bash
# In .env file:
ENABLE_CPU_OFFLOAD=true
ENABLE_ATTENTION_SLICING=true
MAX_MEMORY_FRACTION=0.9
```

### 2. Batch Processing

```bash
# Adjust batch sizes based on GPU memory:
BATCH_SIZE=1  # For RTX 3080
BATCH_SIZE=2  # For RTX 4090
```

### 3. Model Caching

```bash
# Preload models at startup
python -c "
import torch
from workers.avatar_worker import AvatarWorker
worker = AvatarWorker()
await worker.initialize()
"
```

## Troubleshooting

### Common Issues

**1. CUDA Out of Memory**
```bash
# Reduce batch size
BATCH_SIZE=1

# Enable CPU offloading
ENABLE_CPU_OFFLOAD=true

# Reduce video resolution
VIDEO_WIDTH=640
VIDEO_HEIGHT=480
```

**2. Model Download Failures**
```bash
# Retry model download
python scripts/download_models.py download

# Check internet connection and disk space
df -h
```

**3. FFmpeg Errors**
```bash
# Check FFmpeg installation
ffmpeg -version

# Install additional codecs
sudo apt install ubuntu-restricted-extras
```

**4. WebRTC Connection Issues**
```bash
# Check SSL certificates
ls -la data/certs/

# Test STUN servers
# Use online STUN tester
```

### Logs and Debugging

```bash
# Check API logs
tail -f logs/api.log

# Check worker logs
tail -f logs/workers.log

# Enable debug mode
DEBUG=true
LOG_LEVEL=DEBUG
```

### Performance Monitoring

```bash
# Monitor GPU usage
nvidia-smi -l 1

# Monitor system resources
htop

# Check API metrics
curl http://localhost:8000/health
```

## Production Deployment

### 1. Environment Setup

```bash
# Use production settings
DEBUG=false
LOG_LEVEL=INFO
SECRET_KEY=your-secure-secret-key

# Configure proper CORS
ALLOWED_ORIGINS=https://yourdomain.com
```

### 2. Process Management

```bash
# Use systemd or PM2 for process management
# Example systemd service:

[Unit]
Description=AI Avatar API
After=network.target

[Service]
Type=simple
User=avatar
WorkingDirectory=/path/to/AI_Avatar
ExecStart=/path/to/AI_Avatar/venv/bin/python main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

### 3. Load Balancing

```bash
# Use NGINX as reverse proxy
upstream avatar_api {
    server 127.0.0.1:8000;
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
}

server {
    listen 80;
    server_name yourdomain.com;
    
    location / {
        proxy_pass http://avatar_api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## Support and Maintenance

### Regular Maintenance

```bash
# Clean temporary files
find data/temp -type f -mtime +7 -delete

# Clean old sessions
python scripts/cleanup_sessions.py

# Update models
python scripts/download_models.py download
```

### Monitoring

```bash
# Set up monitoring with Prometheus/Grafana
# Metrics available at: http://localhost:9090/metrics
```

### Backup

```bash
# Backup important data
tar -czf backup_$(date +%Y%m%d).tar.gz data/models data/uploads
```

## License Compliance

This system uses only open-source components. Ensure compliance with:

- **Stable Diffusion**: OpenRAIL-M license
- **AnimateDiff**: MIT license
- **ControlNet**: Apache 2.0 license
- **Wav2Lip**: MIT license
- **RVM**: Apache 2.0 license

See `LICENSE_MATRIX.md` for detailed license information.

---

## Quick Start Checklist

- [ ] Install Python 3.10+ and CUDA
- [ ] Clone project and create virtual environment
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Run setup: `python scripts/setup.py`
- [ ] Download models: `python scripts/download_models.py`
- [ ] Configure `.env` file
- [ ] Start API: `python main.py`
- [ ] Start workers: `python workers/start_workers.py`
- [ ] Test with sample files
- [ ] Configure RTMP/WebRTC servers
- [ ] Deploy to production

For additional help, check the troubleshooting section or create an issue in the project repository.
