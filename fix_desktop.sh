#!/bin/bash
# Fix Desktop Entry for LibertySTT

SCRIPT_DIR="/home/mjz/GitProjects/LibertySTT"
DESKTOP_DIR="$HOME/.local/share/applications"
AUTOSTART_DIR="$HOME/.config/autostart"
DESKTOP_FOLDER="$HOME/Desktop"

echo "Fixing LibertySTT desktop entries..."

# 1. Update the template
sed -i "s|Exec=.*|Exec=$SCRIPT_DIR/libertystt.sh|g" "$SCRIPT_DIR/libertystt.desktop"
sed -i "s|Icon=.*|Icon=$SCRIPT_DIR/icon.svg|g" "$SCRIPT_DIR/libertystt.desktop"

# 2. Install to Application Menu
mkdir -p "$DESKTOP_DIR"
cp "$SCRIPT_DIR/libertystt.desktop" "$DESKTOP_DIR/"
chmod +x "$DESKTOP_DIR/libertystt.desktop"
update-desktop-database "$DESKTOP_DIR" 2>/dev/null

# 3. Install to Autostart
mkdir -p "$AUTOSTART_DIR"
cp "$SCRIPT_DIR/libertystt.desktop" "$AUTOSTART_DIR/"

# 4. Install to Desktop Folder
if [ -d "$DESKTOP_FOLDER" ]; then
    cp "$SCRIPT_DIR/libertystt.desktop" "$DESKTOP_FOLDER/"
    chmod +x "$DESKTOP_FOLDER/libertystt.desktop"
fi

echo "✅ Done! You should now see LibertySTT in your application menu and on your desktop."





