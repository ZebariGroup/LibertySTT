#!/bin/bash
# LibertySTT One-Command Installer
# Usage: curl -sSL https://raw.githubusercontent.com/ZebariGroup/LibertySTT/main/install.sh | bash

INSTALL_DIR="$HOME/LibertySTT"

echo "======================================"
echo "🚀 LibertySTT Global Installer"
echo "======================================"

# Check for git
if ! command -v git &> /dev/null; then
    echo "📦 Installing git..."
    sudo apt update && sudo apt install -y git
fi

# Clone the repository
if [ -d "$INSTALL_DIR" ]; then
    echo "📂 Directory $INSTALL_DIR already exists. Updating..."
    cd "$INSTALL_DIR" && git pull
else
    echo "📥 Cloning LibertySTT from GitHub..."
    git clone https://github.com/ZebariGroup/LibertySTT.git "$INSTALL_DIR"
    cd "$INSTALL_DIR"
fi

# Run the setup
chmod +x setup.sh
./setup.sh --yes

echo ""
echo "======================================"
echo "🎉 LibertySTT is now installed!"
echo "======================================"
echo "You can find it in your application menu"
echo "or run it manually with: $INSTALL_DIR/libertystt.sh"
echo "======================================"




