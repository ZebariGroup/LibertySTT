# 🎤 LibertySTT

**Fast and Accurate Speech-to-Text for System-Wide Input**

LibertySTT is a powerful, system-wide speech-to-text application for Linux that lets you dictate text into any application using a simple hotkey. Built with OpenAI's Whisper for accurate transcription.

## ✨ Features

- 🚀 **Fast transcription** - Optimized for speed with multiple model options
- 🎯 **Accurate** - Powered by OpenAI Whisper, one of the most accurate STT engines
- 🌍 **System-wide** - Works in any text field, dialog box, or application
- ⌨️ **Simple hotkey** - Hold Ctrl+Shift to record, release to transcribe
- 💬 **Instant text injection** - Automatically types transcribed text
- 🎨 **Clean GUI** - Visual feedback and status indicator
- ⚙️ **Configurable** - Multiple Whisper models (tiny to large)
- 🔒 **Privacy-first** - All processing happens locally, no cloud services

## 📋 Requirements

- Linux (tested on Ubuntu/Debian)
- Python 3.8+
- Microphone
- GPU (optional, but recommended for faster processing)

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Install system dependencies
sudo apt update
sudo apt install -y python3-pip portaudio19-dev python3-pyqt5 python3-venv

# Run setup script (creates virtual environment and installs packages)
./setup.sh
```

### 2. Run the Application

```bash
# Test installation
./venv/bin/python test_components.py

# Run app
./venv/bin/python main.py
```

On first run, the application will download the Whisper model (this may take a few minutes).

### 3. Use It!

1. The LibertySTT window will open showing the status
2. Click on any text field in any application
3. **Hold Ctrl+Shift** and speak
4. **Release** when done speaking
5. Your speech will be transcribed and automatically typed!

## 📖 Usage Guide

### Basic Operation

1. **Start Recording**: Hold `Ctrl+Shift`
2. **Speak**: Say what you want to transcribe
3. **Stop Recording**: Release `Ctrl+Shift`
4. **Auto-Type**: Transcribed text is automatically inserted

### Model Selection

Choose the right balance of speed vs accuracy:

| Model | Speed | Accuracy | Use Case |
|-------|-------|----------|----------|
| **tiny** | Fastest | Good | Quick notes, simple commands |
| **base** | Fast | Better | General use (recommended) |
| **small** | Medium | Very Good | Important documents |
| **medium** | Slow | Excellent | Professional transcription |
| **large** | Slowest | Best | Maximum accuracy needed |

Change models in the GUI dropdown menu.

### Configuration

Configuration file: `~/.config/libertystt/config.json`

```json
{
  "model": "base",
  "sample_rate": 16000,
  "language": "en",
  "typing_mode": "instant",
  "typing_delay": 0.01,
  "hotkey": "ctrl+shift",
  "min_recording_length": 0.5,
  "auto_paste": true
}
```

**Options:**
- `model`: Whisper model size (tiny/base/small/medium/large)
- `language`: Language code (en, es, fr, etc.) or null for auto-detect
- `typing_mode`: "instant" (paste) or "typed" (simulate typing)
- `auto_paste`: Automatically inject text after transcription
- `min_recording_length`: Minimum recording duration in seconds

## 🔧 Troubleshooting

### No audio input detected

```bash
# List available audio devices
python3 -c "import sounddevice as sd; print(sd.query_devices())"

# Test microphone
python3 -c "import sounddevice as sd; import numpy as np; print('Recording...'); sd.rec(16000, samplerate=16000, channels=1); sd.wait(); print('Done')"
```

### Slow transcription

- Use a smaller model (tiny or base)
- Enable GPU acceleration (CUDA)
- Reduce recording length

### Text not injecting

- Make sure the target application is focused
- Try changing `typing_mode` to "typed" in config
- Check X11 permissions

### CUDA/GPU Issues

```bash
# Check if CUDA is available
python3 -c "import torch; print(torch.cuda.is_available())"

# Force CPU mode if needed (edit stt_engine.py)
# Change: self.device = "cpu"
```

## 🎯 Use Cases

- **Writing emails** - Dictate responses quickly
- **Coding comments** - Add documentation by voice
- **Chat messages** - Quick replies in messaging apps
- **Document editing** - Hands-free text entry
- **Accessibility** - Alternative input method
- **Terminal commands** - Voice-controlled CLI (with care!)

## 🔐 Privacy

LibertySTT processes all audio **locally** on your machine. No data is sent to cloud services. Your speech never leaves your computer.

## ⚡ Performance Tips

1. **Use GPU**: Install CUDA-capable PyTorch for 5-10x speedup
2. **Start with 'base' model**: Best balance of speed and accuracy
3. **Short recordings**: Keep recordings under 30 seconds for faster processing
4. **Close unnecessary apps**: Free up system resources

## 🛠️ Advanced Usage

### Run on Startup

Create a `.desktop` file in `~/.config/autostart/`:

```bash
cat > ~/.config/autostart/libertystt.desktop << EOF
[Desktop Entry]
Type=Application
Name=LibertySTT
Exec=/usr/bin/python3 /home/mjz/GitProjects/LibertySTT/main.py
Hidden=false
NoDisplay=false
X-GNOME-Autostart-enabled=true
EOF
```

### Run in Background

```bash
nohup python3 main.py &> /tmp/libertystt.log &
```

### Custom Hotkey

Edit `hotkey_listener.py` to customize the hotkey combination.

## 📝 License

This project is open source and available for personal and commercial use.

## 🙏 Credits

- **OpenAI Whisper** - STT engine
- **PyQt5** - GUI framework
- **sounddevice** - Audio capture
- **pynput** - Keyboard control

## 🐛 Known Issues

- May require X11 (Wayland support limited)
- Some applications may block keyboard simulation
- First transcription is slower (model loading)

## 📬 Support

For issues, questions, or contributions, please check the documentation or create an issue.

---

**Made with ❤️ for the Linux community**

🎤 Happy dictating!
