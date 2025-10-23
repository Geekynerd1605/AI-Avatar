from pydantic_settings import BaseSettings
from typing import Optional, List
import os


class Settings(BaseSettings):
    # Application
    app_name: str = "AI Avatar Streaming System"
    app_version: str = "1.0.0"
    debug: bool = False
    log_level: str = "INFO"
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 1
    
    # Database
    database_url: str = "sqlite:///./data/avatar_sessions.db"
    
    # Redis
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: Optional[str] = None
    
    # File Storage
    upload_dir: str = "./data/uploads"
    models_dir: str = "./data/models"
    temp_dir: str = "./data/temp"
    output_dir: str = "./data/outputs"
    
    # Session
    max_sessions: int = 10
    session_timeout: int = 3600
    chunk_size: float = 2.0
    frame_rate: int = 25
    video_width: int = 1280
    video_height: int = 720
    
    # GPU
    cuda_visible_devices: str = "0"
    torch_device: str = "cuda"
    enable_mixed_precision: bool = True
    max_memory_fraction: float = 0.9
    
    # Models
    tts_model_name: str = "tts_models/en/ljspeech/tacotron2-DDC"
    tts_vocoder_name: str = "vocoder_models/en/ljspeech/multiband-melgan"
    pose_model_name: str = "mmpose/configs/body_2d_keypoint/topdown_heatmap/coco/td-hm_hrnet-w48_dark-8xb32-210e_coco-256x192.py"
    pose_checkpoint: str = "https://download.openmmlab.com/mmpose/top_down/hrnet/hrnet_w48_coco_256x192-b9e0b3ab_20200708.pth"
    diffusion_model_id: str = "runwayml/stable-diffusion-v1-5"
    animatediff_model_id: str = "guoyww/animatediff-motion-adapter-v1-5-2"
    controlnet_model_id: str = "lllyasviel/sd-controlnet-openpose"
    ip_adapter_model_id: str = "h94/IP-Adapter"
    wav2lip_model_path: str = "./data/models/wav2lip_gan.pth"
    rvm_model_path: str = "./data/models/rvm_mobilenetv3.pth"
    
    # Streaming
    rtmp_enabled: bool = True
    rtmp_server_url: str = "rtmp://localhost:1935/live"
    rtmp_key_prefix: str = "avatar"
    webrtc_enabled: bool = True
    webrtc_stun_servers: str = "stun:stun.l.google.com:19302"
    webrtc_turn_servers: str = ""
    webrtc_cert_path: str = "./data/certs/cert.pem"
    webrtc_key_path: str = "./data/certs/key.pem"
    
    # Performance
    batch_size: int = 1
    num_inference_steps: int = 20
    guidance_scale: float = 7.5
    enable_cpu_offload: bool = False
    enable_attention_slicing: bool = True
    
    # Monitoring
    prometheus_enabled: bool = True
    prometheus_port: int = 9090
    metrics_enabled: bool = True
    
    # Security
    secret_key: str = "your-secret-key-change-this-in-production"
    allowed_origins: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    max_file_size: str = "100MB"
    
    # Development
    reload: bool = False
    access_log: bool = True
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()


def ensure_directories():
    """Ensure all required directories exist"""
    directories = [
        settings.upload_dir,
        settings.models_dir,
        settings.temp_dir,
        settings.output_dir,
        os.path.dirname(settings.webrtc_cert_path),
        os.path.dirname(settings.webrtc_key_path),
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
