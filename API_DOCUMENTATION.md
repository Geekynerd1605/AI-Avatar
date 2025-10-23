# AI Avatar System - API Documentation

## Overview

The AI Avatar System provides a REST API for creating and managing real-time avatar streaming sessions. The system generates full-body AI avatars that speak provided scripts and can be streamed via RTMP or WebRTC.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, no authentication is required. In production, implement proper API key or JWT authentication.

## Endpoints

### Health Check

#### GET /

Returns basic system information.

**Response:**
```json
{
  "message": "AI Avatar Streaming System",
  "version": "1.0.0",
  "status": "running"
}
```

#### GET /health

Returns detailed health status of all system components.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z",
  "services": {
    "session_manager": {
      "status": "healthy",
      "active_sessions": 2,
      "database_connected": true
    },
    "streaming_service": {
      "status": "healthy",
      "active_streams": 1,
      "protocols": ["rtmp", "webrtc"]
    },
    "task_queue": {
      "status": "healthy",
      "active_tasks": 0,
      "workers": {
        "tts": "healthy",
        "motion": "healthy",
        "avatar": "healthy",
        "lipsync": "healthy",
        "matte": "healthy",
        "compositor": "healthy"
      }
    }
  }
}
```

### Session Management

#### POST /sessions

Create a new avatar session.

**Request:**
- Content-Type: `multipart/form-data`
- Fields:
  - `script` (string, required): Text script for the avatar to speak
  - `avatar` (file, required): Avatar photo (JPG/PNG, max 100MB)
  - `background` (file, required): Background video (MP4, max 100MB)
  - `logo` (file, optional): Logo overlay image (PNG/JPG, max 100MB)

**Response:**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "created",
  "created_at": "2024-01-01T00:00:00Z",
  "script": "Hello world, this is a test script"
}
```

**Example cURL:**
```bash
curl -X POST "http://localhost:8000/sessions" \
     -F "script=Hello world, this is a test script" \
     -F "avatar=@avatar.jpg" \
     -F "background=@background.mp4" \
     -F "logo=@logo.png"
```

#### GET /sessions/{session_id}/status

Get the current status and progress of a session.

**Response:**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "processing",
  "progress": 65.5,
  "current_step": "Avatar Animation",
  "fps": null,
  "latency": null,
  "error": null
}
```

**Status Values:**
- `created`: Session created, waiting to start processing
- `processing`: Currently processing through the pipeline
- `ready`: Processing complete, ready for streaming
- `streaming`: Currently streaming
- `error`: Error occurred during processing
- `stopped`: Streaming stopped

#### POST /sessions/{session_id}/start

Start streaming for a completed session.

**Parameters:**
- `protocol` (query, optional): Streaming protocol (`rtmp` or `webrtc`). Default: `rtmp`

**Response:**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "streaming_url": "rtmp://localhost:1935/live/avatar_550e8400-e29b-41d4-a716-446655440000",
  "protocol": "rtmp",
  "status": "streaming"
}
```

**Example cURL:**
```bash
curl -X POST "http://localhost:8000/sessions/550e8400-e29b-41d4-a716-446655440000/start?protocol=rtmp"
```

#### DELETE /sessions/{session_id}

Stop streaming and delete a session.

**Response:**
```json
{
  "message": "Session deleted successfully"
}
```

#### GET /sessions

List all active sessions.

**Response:**
```json
{
  "sessions": [
    {
      "session_id": "550e8400-e29b-41d4-a716-446655440000",
      "script": "Hello world",
      "status": "streaming",
      "created_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

## Error Responses

All endpoints may return error responses in the following format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

**Common HTTP Status Codes:**
- `400 Bad Request`: Invalid request parameters
- `404 Not Found`: Session not found
- `413 Payload Too Large`: File size exceeds limit
- `500 Internal Server Error`: Server error

**Example Error Response:**
```json
{
  "detail": "Session not found"
}
```

## Processing Pipeline

The system processes sessions through the following pipeline:

1. **Text-to-Speech**: Convert script to audio
2. **Motion Generation**: Generate pose sequence from audio
3. **Avatar Animation**: Create video frames using AnimateDiff
4. **Lip Sync**: Apply Wav2Lip for accurate mouth movements
5. **Video Matting**: Extract alpha matte using RVM
6. **Compositing**: Composite avatar over background with logo

## Streaming Protocols

### RTMP Streaming

RTMP streams are pushed to an RTMP server and can be consumed by any RTMP-compatible player or streaming platform.

**RTMP URL Format:**
```
rtmp://{server_url}/{application}/{stream_key}
```

**Example:**
```
rtmp://localhost:1935/live/avatar_550e8400-e29b-41d4-a716-446655440000
```

### WebRTC Streaming

WebRTC provides low-latency streaming suitable for real-time applications.

**WebRTC Connection:**
1. Start WebRTC session via API
2. Handle SDP offer/answer exchange
3. Exchange ICE candidates
4. Establish peer connection

## Rate Limits

- Maximum concurrent sessions: 10 (configurable)
- Maximum file size: 100MB per file
- Session timeout: 1 hour (configurable)

## WebSocket Events (Future)

For real-time updates, WebSocket connections will be available at:

```
ws://localhost:8000/ws/{session_id}
```

**Events:**
- `progress`: Processing progress updates
- `status`: Status changes
- `error`: Error notifications
- `ready`: Processing complete

## Examples

### Complete Workflow

```python
import requests
import time

# 1. Create session
files = {
    'script': 'Welcome to our presentation!',
    'avatar': open('avatar.jpg', 'rb'),
    'background': open('background.mp4', 'rb'),
    'logo': open('logo.png', 'rb')
}

response = requests.post('http://localhost:8000/sessions', files=files)
session_data = response.json()
session_id = session_data['session_id']

# 2. Monitor processing
while True:
    response = requests.get(f'http://localhost:8000/sessions/{session_id}/status')
    status = response.json()
    
    print(f"Status: {status['status']}, Progress: {status['progress']}%")
    
    if status['status'] == 'ready':
        break
    elif status['status'] == 'error':
        print(f"Error: {status['error']}")
        break
    
    time.sleep(5)

# 3. Start streaming
response = requests.post(f'http://localhost:8000/sessions/{session_id}/start?protocol=rtmp')
streaming_info = response.json()
print(f"Streaming URL: {streaming_info['streaming_url']}")

# 4. Cleanup
requests.delete(f'http://localhost:8000/sessions/{session_id}')
```

### JavaScript Example

```javascript
async function createAvatarSession(script, avatarFile, backgroundFile, logoFile) {
    const formData = new FormData();
    formData.append('script', script);
    formData.append('avatar', avatarFile);
    formData.append('background', backgroundFile);
    formData.append('logo', logoFile);
    
    const response = await fetch('/sessions', {
        method: 'POST',
        body: formData
    });
    
    return await response.json();
}

async function monitorSession(sessionId) {
    const response = await fetch(`/sessions/${sessionId}/status`);
    return await response.json();
}

async function startStreaming(sessionId, protocol = 'rtmp') {
    const response = await fetch(`/sessions/${sessionId}/start?protocol=${protocol}`, {
        method: 'POST'
    });
    
    return await response.json();
}
```

## Configuration

The API behavior can be configured via environment variables in the `.env` file:

```bash
# Server settings
HOST=0.0.0.0
PORT=8000
DEBUG=false

# File limits
MAX_FILE_SIZE=100MB
MAX_SESSIONS=10

# Processing settings
CHUNK_SIZE=2.0
FRAME_RATE=25
VIDEO_WIDTH=1280
VIDEO_HEIGHT=720

# Streaming settings
RTMP_ENABLED=true
RTMP_SERVER_URL=rtmp://localhost:1935/live
WEBRTC_ENABLED=true
```

## Monitoring and Metrics

### Prometheus Metrics

Metrics are available at `http://localhost:9090/metrics` when enabled:

- `avatar_sessions_total`: Total sessions created
- `avatar_sessions_active`: Currently active sessions
- `avatar_processing_duration_seconds`: Processing time per session
- `avatar_streaming_fps`: Current streaming FPS
- `avatar_streaming_latency_ms`: Streaming latency

### Logs

Logs are written to:
- API logs: `logs/api.log`
- Worker logs: `logs/workers.log`
- Error logs: `logs/errors.log`

## Troubleshooting

### Common Issues

1. **Session stuck in "processing"**
   - Check worker logs for errors
   - Verify GPU memory availability
   - Restart workers if needed

2. **RTMP streaming fails**
   - Verify RTMP server is running
   - Check network connectivity
   - Validate RTMP URL format

3. **WebRTC connection issues**
   - Check SSL certificates
   - Verify STUN/TURN server configuration
   - Test with different browsers

### Debug Mode

Enable debug mode for detailed logging:

```bash
DEBUG=true
LOG_LEVEL=DEBUG
```

This will provide detailed information about the processing pipeline and help identify issues.
