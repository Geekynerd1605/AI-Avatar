# Quick Manual Setup for POC Demo

Since the automated setup had some issues, here's a simple manual setup:

## 🚀 **Manual Setup (2 minutes)**

### **Step 1: Create Virtual Environment**
```bash
python3 -m venv poc_venv
```

### **Step 2: Activate Virtual Environment**
```bash
source poc_venv/bin/activate
```

### **Step 3: Install Requirements**
```bash
# Try pip3 first, then pip
pip3 install --upgrade pip3
# OR if pip3 doesn't work:
python3 -m pip install --upgrade pip
pip3 install -r requirements-poc.txt
```

### **Step 4: Test Installation**
```bash
python3 -c "
import torch
import cv2
import PIL
import TTS
import librosa
import soundfile
print('✅ All packages imported successfully')
print(f'PyTorch version: {torch.__version__}')
"
```

### **Step 5: Run the Demo**
```bash
python3 poc_demo.py
```

## 🎯 **Alternative: Direct Installation**

If you prefer to install packages globally (not recommended but works for demo):

```bash
# Install packages directly using python3 -m pip
python3 -m pip install torch torchvision torchaudio
python3 -m pip install opencv-python Pillow
python3 -m pip install TTS librosa soundfile
python3 -m pip install numpy requests tqdm

# Run demo
python3 poc_demo.py
```

## 🔧 **Troubleshooting**

### **If pip/pip3 is not found:**
```bash
# Use python3 -m pip instead
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements-poc.txt
```

### **If packages fail to install:**
```bash
# Install one by one using python3 -m pip
python3 -m pip install torch
python3 -m pip install torchvision  
python3 -m pip install torchaudio
python3 -m pip install opencv-python
python3 -m pip install TTS
python3 -m pip install librosa
python3 -m pip install soundfile
python3 -m pip install numpy
python3 -m pip install requests
python3 -m pip install tqdm
```

### **If FFmpeg is missing:**
```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt install ffmpeg

# Check if installed
ffmpeg -version
```

## ✅ **Quick Test**

Once everything is installed, test with:

```bash
python3 poc_demo.py --text "Hello world, this is a test!"
```

You should see:
- ✅ Speech generation
- ✅ Video creation
- ✅ Final output in `poc_output/final_avatar_demo.mp4`
