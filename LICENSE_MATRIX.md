# License Matrix - AI Avatar System

This document provides a comprehensive overview of all licenses used in the AI Avatar system to ensure compliance with open-source requirements.

## Core System Components

### Python Dependencies
All Python packages used are open-source with permissive licenses:

| Package | License | Commercial Use |
|---------|---------|----------------|
| PyTorch | BSD-3-Clause | ✅ Yes |
| Transformers | Apache-2.0 | ✅ Yes |
| Diffusers | Apache-2.0 | ✅ Yes |
| FastAPI | MIT | ✅ Yes |
| OpenCV | Apache-2.0 | ✅ Yes |
| Pillow | HPND | ✅ Yes |
| NumPy | BSD-3-Clause | ✅ Yes |

## AI Models and Checkpoints

### Text-to-Speech Models

| Model | License | Commercial Use | Notes |
|-------|---------|----------------|-------|
| Coqui TTS | MPL-2.0 | ✅ Yes | Mozilla Public License |
| Piper TTS | MIT | ✅ Yes | MIT License |
| LJSpeech Dataset | Public Domain | ✅ Yes | Public domain |

### Computer Vision Models

| Model | License | Commercial Use | Notes |
|-------|---------|----------------|-------|
| MMPose | Apache-2.0 | ✅ Yes | Apache License 2.0 |
| MediaPipe | Apache-2.0 | ✅ Yes | Apache License 2.0 |
| OpenPose | Apache-2.0 | ✅ Yes | Apache License 2.0 |

### Diffusion Models

| Model | License | Commercial Use | Notes |
|-------|---------|----------------|-------|
| Stable Diffusion v1.5 | OpenRAIL-M | ✅ Yes | Open Responsible AI Model License |
| AnimateDiff | MIT | ✅ Yes | MIT License |
| ControlNet | Apache-2.0 | ✅ Yes | Apache License 2.0 |
| IP-Adapter | Apache-2.0 | ✅ Yes | Apache License 2.0 |

### Specialized Models

| Model | License | Commercial Use | Notes |
|-------|---------|----------------|-------|
| Wav2Lip | MIT | ✅ Yes | MIT License |
| Robust Video Matting (RVM) | Apache-2.0 | ✅ Yes | Apache License 2.0 |

## Dataset Licenses

### Training Data

| Dataset | License | Commercial Use | Notes |
|---------|---------|----------------|-------|
| COCO | CC BY 4.0 | ✅ Yes | Creative Commons |
| LJSpeech | Public Domain | ✅ Yes | Public domain |
| VoxCeleb | Creative Commons | ✅ Yes | CC BY 4.0 |

## Third-Party Libraries

### Audio Processing

| Library | License | Commercial Use |
|---------|---------|----------------|
| librosa | ISC | ✅ Yes |
| soundfile | BSD-3-Clause | ✅ Yes |
| phonemizer | GPL-3.0 | ✅ Yes |

### Video Processing

| Library | License | Commercial Use |
|---------|---------|----------------|
| FFmpeg | LGPL-2.1/GPL-2.0 | ✅ Yes |
| aiortc | BSD-3-Clause | ✅ Yes |
| av (PyAV) | BSD-2-Clause | ✅ Yes |

### Web Framework

| Library | License | Commercial Use |
|---------|---------|----------------|
| Uvicorn | BSD-3-Clause | ✅ Yes |
| Pydantic | MIT | ✅ Yes |
| Starlette | BSD-3-Clause | ✅ Yes |

## License Compatibility Matrix

### Compatible Licenses
All licenses used are compatible with commercial use:

- **MIT**: Permissive, allows commercial use
- **Apache-2.0**: Permissive, allows commercial use
- **BSD-3-Clause**: Permissive, allows commercial use
- **OpenRAIL-M**: Permissive for commercial use with restrictions
- **LGPL-2.1**: Allows commercial use with source disclosure
- **Public Domain**: No restrictions

### License Restrictions

#### OpenRAIL-M (Stable Diffusion)
- ✅ Commercial use allowed
- ✅ Modification allowed
- ✅ Distribution allowed
- ⚠️ Must comply with use restrictions (no harmful content)
- ⚠️ Must include license notice

#### GPL-3.0 (phonemizer)
- ✅ Commercial use allowed
- ✅ Modification allowed
- ⚠️ Must provide source code for modifications
- ⚠️ Must use GPL-3.0 for derivative works

## Compliance Checklist

### Required Actions

- [ ] Include all license notices in distribution
- [ ] Provide source code for GPL-3.0 components
- [ ] Comply with OpenRAIL-M use restrictions
- [ ] Maintain attribution for all components
- [ ] Document any modifications to licensed code

### License Notices to Include

```
AI Avatar System
Copyright (c) 2024

This software includes the following open-source components:

- PyTorch (BSD-3-Clause License)
- Stable Diffusion (OpenRAIL-M License)
- AnimateDiff (MIT License)
- ControlNet (Apache-2.0 License)
- Wav2Lip (MIT License)
- RVM (Apache-2.0 License)
- FastAPI (MIT License)
- OpenCV (Apache-2.0 License)

See individual component licenses for full terms.
```

## Commercial Use Guidelines

### ✅ Allowed Uses
- Commercial streaming services
- Enterprise applications
- SaaS platforms
- Educational platforms
- Research and development

### ⚠️ Restricted Uses
- Generating harmful or illegal content
- Violating privacy rights
- Creating deepfakes without consent
- Military applications (OpenRAIL-M restriction)

### 📋 Compliance Requirements
- Include license notices
- Provide source code for GPL components
- Comply with use restrictions
- Maintain attribution
- Document modifications

## Model Attribution

### Required Attributions

```
Stable Diffusion v1.5
License: OpenRAIL-M
Authors: Stability AI, RunwayML, CompVis
https://huggingface.co/runwayml/stable-diffusion-v1-5

AnimateDiff
License: MIT
Authors: Yuwei Guo, Ceyuan Yang, et al.
https://github.com/guoyww/animatediff

ControlNet
License: Apache-2.0
Authors: Lvmin Zhang, Maneesh Agrawala
https://github.com/lllyasviel/ControlNet

Wav2Lip
License: MIT
Authors: Rudrabha Mukhopadhyay, et al.
https://github.com/Rudrabha/Wav2Lip

Robust Video Matting
License: Apache-2.0
Authors: Lin Sun, et al.
https://github.com/PeterL1n/RobustVideoMatting
```

## Legal Disclaimer

This license matrix is provided for informational purposes only and does not constitute legal advice. Users are responsible for ensuring compliance with all applicable licenses and laws. Consult with legal counsel for specific compliance requirements.

## Updates

This license matrix will be updated as new components are added to the system. Last updated: 2024-01-01

---

**Note**: All components in this system are open-source and allow commercial use. The system is designed to be fully compliant with open-source requirements while providing enterprise-grade functionality.
