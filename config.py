"""
Configuration management for LibertySTT
"""
import json
import os
from pathlib import Path
from typing import Dict, Any


class Config:
    """Configuration manager for LibertySTT"""
    
    DEFAULT_CONFIG = {
        "model": "tiny",  # Faster default for CPU
        "sample_rate": 16000,  # Audio sample rate
        "language": "en",  # Language for transcription (or None for auto-detect)
        "typing_mode": "instant",  # instant or typed
        "typing_delay": 0.01,  # Delay between keystrokes in typed mode
        "hotkey": "ctrl+shift",  # Hotkey combination
        "min_recording_length": 0.5,  # Minimum recording length in seconds
        "auto_paste": True,  # Automatically paste after transcription
    }
    
    def __init__(self, config_path: str = None):
        """
        Initialize configuration
        
        Args:
            config_path: Path to config file (default: ~/.config/libertystt/config.json)
        """
        if config_path is None:
            config_dir = Path.home() / ".config" / "libertystt"
            config_dir.mkdir(parents=True, exist_ok=True)
            config_path = config_dir / "config.json"
        
        self.config_path = Path(config_path)
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default"""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
                    # Merge with defaults to handle new config options
                    return {**self.DEFAULT_CONFIG, **config}
            except Exception as e:
                print(f"Error loading config: {e}")
                return self.DEFAULT_CONFIG.copy()
        else:
            # Create default config file
            self.save_config(self.DEFAULT_CONFIG)
            return self.DEFAULT_CONFIG.copy()
    
    def save_config(self, config: Dict[str, Any] = None):
        """Save configuration to file"""
        if config is None:
            config = self.config
        
        try:
            with open(self.config_path, 'w') as f:
                json.dump(config, f, indent=2)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def get(self, key: str, default=None):
        """Get configuration value"""
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any):
        """Set configuration value and save"""
        self.config[key] = value
        self.save_config()
    
    def update(self, updates: Dict[str, Any]):
        """Update multiple configuration values"""
        self.config.update(updates)
        self.save_config()

