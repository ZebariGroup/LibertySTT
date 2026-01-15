#!/bin/bash
# LibertySTT Setup Script

echo "======================================"
echo "🎤 LibertySTT Setup"
echo "======================================"
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version

if [ $? -ne 0 ]; then
    echo "❌ Python 3 is not installed!"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

# Check if running on Linux
if [[ "$OSTYPE" != "linux-gnu"* ]]; then
    echo "⚠️  Warning: This application is designed for Linux"
fi

# Install system dependencies
echo ""
echo "Installing system dependencies..."
echo "This requires sudo privileges"
echo ""

sudo apt update
sudo apt install -y python3-pip portaudio19-dev python3-pyqt5 python3-dev python3-venv

if [ $? -ne 0 ]; then
    echo "❌ Failed to install system dependencies"
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

if [ $? -ne 0 ]; then
    echo "❌ Failed to create virtual environment. Make sure python3-venv is installed."
    exit 1
fi

# Install Python dependencies
echo ""
echo "Installing Python packages into virtual environment..."
echo "This may take several minutes..."
echo ""

./venv/bin/pip install --upgrade pip
./venv/bin/pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Failed to install Python packages"
    exit 1
fi

# Make scripts executable
chmod +x main.py
chmod +x libertystt.sh
chmod +x test_components.py

# Create config directory
mkdir -p ~/.config/libertystt

# Optional: Install desktop entry
INSTALL_DESKTOP="n"
if [[ "$1" == "--yes" || "$1" == "-y" ]]; then
    INSTALL_DESKTOP="y"
else
    echo ""
    read -p "Do you want to install a desktop shortcut? (y/n) " -n 1 -r
    echo ""
    INSTALL_DESKTOP=$REPLY
fi

if [[ $INSTALL_DESKTOP =~ ^[Yy]$ ]]; then
    DESKTOP_DIR="$HOME/.local/share/applications"
    mkdir -p "$DESKTOP_DIR"
    cp libertystt.desktop "$DESKTOP_DIR/"
    # Update paths in desktop file to absolute paths
    sed -i "s|Exec=.*|Exec=$PWD/libertystt.sh|g" "$DESKTOP_DIR/libertystt.desktop"
    sed -i "s|Icon=.*|Icon=$PWD/icon.svg|g" "$DESKTOP_DIR/libertystt.desktop"
    chmod +x "$DESKTOP_DIR/libertystt.desktop"
    
    # Update desktop database
    update-desktop-database "$DESKTOP_DIR" 2>/dev/null
    
    # Also copy to Desktop folder if it exists
    if [ -d "$HOME/Desktop" ]; then
        cp "$DESKTOP_DIR/libertystt.desktop" "$HOME/Desktop/"
        chmod +x "$HOME/Desktop/libertystt.desktop"
        echo "✅ Desktop icon placed on your Desktop"
    fi

    echo "✅ Application menu entry installed to $DESKTOP_DIR"
    
    # Also add to autostart
    AUTOSTART_DIR="$HOME/.config/autostart"
    mkdir -p "$AUTOSTART_DIR"
    cp "$DESKTOP_DIR/libertystt.desktop" "$AUTOSTART_DIR/"
    echo "✅ Added to autostart"
fi

echo ""
echo "======================================"
echo "✅ Setup Complete!"
echo "======================================"
echo ""
echo "To start LibertySTT, you can now:"
echo "1. Run: ./libertystt.sh"
echo "2. Find it in your application menu (if shortcut was installed)"
echo ""
echo "First run will download the Whisper model (stored in ~/.cache/whisper)."
echo ""
echo "🎤 Happy dictating!"
echo ""

