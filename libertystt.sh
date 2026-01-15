#!/bin/bash
# LibertySTT Launcher
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"
# Pass all arguments to the python script (e.g. --minimized)
./venv/bin/python main.py "$@"

