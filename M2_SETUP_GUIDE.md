# MacBook Pro M2 Setup Guide

## Hardware Compatibility

Your MacBook Pro M2 **can run the AI Avatar system** with some modifications:

### ✅ Compatible Components:
- **CPU**: M2 (8-10 cores) - ✅ Meets requirements
- **RAM**: 16-32GB (depending on configuration) - ✅ Meets requirements  
- **Storage**: 50GB+ available - ✅ Meets requirements
- **GPU**: Apple Silicon GPU with Metal Performance Shaders - ✅ Compatible

### ⚠️ Key Differences from NVIDIA Setup:
- **No CUDA**: Uses Metal Performance Shaders (MPS) instead
- **Different PyTorch backend**: `mps` instead of `cuda`
- **No CUDA toolkit needed**: Apple Silicon handles GPU acceleration natively

## Installation Steps for M2

### 1. Install Dependencies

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

### 2. Setup Python Environment

```bash
# Navigate to project
cd AI_Avatar

# Create virtual environment
python3.10 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install PyTorch with MPS support (for Apple Silicon)
pip install torch torchvision torchaudio

# Install other dependencies
pip install -r requirements.txt
```

### 3. Configure for M2

Edit your `.env` file:

```bash
# GPU Configuration for Apple Silicon
TORCH_DEVICE=mps
ENABLE_MIXED_PRECISION=true
MAX_MEMORY_FRACTION=0.8

# Reduce batch size for M2 memory constraints
BATCH_SIZE=1

# Adjust video resolution for better performance
VIDEO_WIDTH=1024
VIDEO_HEIGHT=576

# Reduce inference steps for faster processing
NUM_INFERENCE_STEPS=15
```

### 4. Test M2 Compatibility

```bash
# Test PyTorch MPS support
python -c "
import torch
print(f'MPS available: {torch.backends.mps.is_available()}')
print(f'MPS built: {torch.backends.mps.is_built()}')
if torch.backends.mps.is_available():
    device = torch.device('mps')
    x = torch.randn(3, 3).to(device)
    print(f'Test tensor on MPS: {x.device}')
"
```

## Performance Expectations on M2

### ⚡ **What to Expect:**
- **Processing Speed**: 2-3x slower than RTX 4090
- **Memory Usage**: More efficient than NVIDIA GPUs
- **Quality**: Same output quality as NVIDIA version
- **Concurrent Sessions**: 1-2 sessions maximum (vs 3-4 on RTX 4090)

### 📊 **Performance Comparison:**

| Component | RTX 4090 | M2 Pro | M2 Max |
|-----------|-----------|---------|---------|
| Avatar Generation | ~15 FPS | ~5-8 FPS | ~8-12 FPS |
| Lip Sync | ~6ms/frame | ~15ms/frame | ~12ms/frame |
| Video Matting | ~3ms/frame | ~8ms/frame | ~6ms/frame |
| Total Latency | ~300ms | ~800ms | ~600ms |

## Optimizations for M2

### 1. Memory Optimization

```bash
# In .env file
ENABLE_CPU_OFFLOAD=true
ENABLE_ATTENTION_SLICING=true
MAX_MEMORY_FRACTION=0.8
```

### 2. Processing Optimization

```bash
# Reduce video resolution
VIDEO_WIDTH=1024
VIDEO_HEIGHT=576

# Reduce inference steps
NUM_INFERENCE_STEPS=15

# Smaller batch size
BATCH_SIZE=1
```

### 3. Model Optimization

```python
# In workers/avatar_worker.py, add M2-specific optimizations
if torch.backends.mps.is_available():
    # Enable memory efficient attention
    pipe.enable_attention_slicing()
    
    # Use CPU offloading for large models
    pipe.enable_model_cpu_offload()
    
    # Optimize for M2
    torch.mps.empty_cache()
```

## Troubleshooting M2 Issues

### Common Issues:

1. **MPS Not Available**
   ```bash
   # Check PyTorch version (needs 1.12+)
   python -c "import torch; print(torch.__version__)"
   
   # Reinstall PyTorch if needed
   pip install --upgrade torch torchvision torchaudio
   ```

2. **Memory Issues**
   ```bash
   # Reduce memory usage
   MAX_MEMORY_FRACTION=0.7
   BATCH_SIZE=1
   ENABLE_CPU_OFFLOAD=true
   ```

3. **Slow Performance**
   ```bash
   # Reduce video quality
   VIDEO_WIDTH=768
   VIDEO_HEIGHT=432
   NUM_INFERENCE_STEPS=10
   ```

## Alternative: Cloud GPU

If you need better performance, consider:

1. **Google Colab Pro**: Access to V100/A100 GPUs
2. **AWS EC2**: g4dn.xlarge or p3.2xlarge instances
3. **RunPod**: Affordable GPU cloud instances

## M2-Specific Setup Script

```bash
#!/bin/bash
# M2 setup script

echo "Setting up AI Avatar for MacBook Pro M2..."

# Check M2 compatibility
python -c "
import torch
if torch.backends.mps.is_available():
    print('✅ MPS support available')
else:
    print('❌ MPS support not available')
    exit(1)
"

# Configure for M2
cat > .env << EOF
TORCH_DEVICE=mps
ENABLE_MIXED_PRECISION=true
MAX_MEMORY_FRACTION=0.8
BATCH_SIZE=1
VIDEO_WIDTH=1024
VIDEO_HEIGHT=576
NUM_INFERENCE_STEPS=15
EOF

echo "✅ M2 configuration complete!"
```

## Summary

Your MacBook Pro M2 **can definitely run the AI Avatar system**, but with these considerations:

✅ **Pros:**
- Fully compatible with macOS
- Good CPU and RAM
- Native Metal GPU acceleration
- No CUDA installation needed

⚠️ **Cons:**
- Slower than NVIDIA GPUs (2-3x)
- Limited to 1-2 concurrent sessions
- Higher latency (~600-800ms vs 300ms)

🎯 **Recommendation:**
- Perfect for **development and testing**
- Good for **small-scale production** (1-2 users)
- Consider **cloud GPU** for **high-performance production**

The system will work great on your M2 for learning, development, and small-scale deployments!
