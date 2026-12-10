# FrameForge

A fast, offline video frame and snapshot extractor available as both a **Windows Desktop App** and a **Browser Web App**.

## Features
- Extract frames at fixed second intervals (`0.1s` precision)
- Trim exact start and end timestamps
- Export in `JPG` (adjustable quality) or lossless `PNG`
- Live frame preview and video metadata readout (Resolution, FPS, Duration)

## Download (Windows `.exe`)
Download the latest standalone `FrameForge.exe` from the [Releases](https://github.com/Ibrahim-101011/FrameForge/releases) page—no Python installation required.

## Run from Source

### Desktop App (Python)
```bash
cd desktop
pip install -r requirements.txt
python frame_extractor.py