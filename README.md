# AI Avatar Real-Time Streaming System

A production-grade, open-source AI avatar system that generates live video streams featuring full-body avatars speaking provided scripts.

## Features

- **Full-Body Avatar Synthesis**: Generate realistic avatars from a single photo
- **Real-Time Processing**: Near real-time video generation suitable for live streaming
- **Multiple Input Support**: Text scripts, avatar photos, background videos, logo overlays
- **Dual Streaming**: RTMP and WebRTC output support
- **Open Source**: 100% open-source technologies, no paid APIs

## Quick Start

1. **Prerequisites**:
   ```bash
   # Install Python 3.10+
   python --version
   
   # Install CUDA toolkit (for GPU acceleration)
   nvidia-smi
   ```

2. **Setup Environment**:
   ```bash
   # Clone and setup
   cd AI_Avatar
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   
   # Install dependencies
   pip install -r requirements.txt
   
   # Setup environment variables
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Download Models**:
   ```bash
   python scripts/download_models.py
   ```

4. **Run the System**:
   ```bash
   # Start the API server
   python main.py
   
   # In another terminal, start workers
   python workers/start_workers.py
   ```

5. **Test the System**:
   ```bash
   # Upload files and start streaming
   curl -X POST "http://localhost:8000/sessions" \
        -F "script=Hello world, this is a test script" \
        -F "avatar=@avatar.jpg" \
        -F "background=@background.mp4" \
        -F "logo=@logo.png"
   ```

## API Endpoints

- `POST /sessions` - Create new avatar session
- `POST /sessions/{id}/start` - Start streaming (RTMP/WebRTC)
- `GET /sessions/{id}/status` - Get session status
- `DELETE /sessions/{id}` - Stop and cleanup session

## Architecture

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│   FastAPI   │────│   Workers    │────│  Streaming  │
│   Service   │    │              │    │   Output    │
└─────────────┘    └──────────────┘    └─────────────┘
       │                   │                   │
       │                   │                   │
   Session Mgmt      TTS → Motion →        RTMP/WebRTC
                     Avatar → LipSync
```

## Hardware Requirements

- **Minimum**: RTX 3080 (10GB VRAM), 16GB RAM, 8 CPU cores
- **Recommended**: RTX 4090 (24GB VRAM), 32GB RAM, 16 CPU cores
- **Storage**: 50GB+ free space for models and temporary files

## License

This project uses only open-source components. See `LICENSE_MATRIX.md` for detailed license information.

## Support

For issues and questions, please check the troubleshooting section in the setup guide.
