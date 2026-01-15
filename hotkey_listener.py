"""
Hotkey listener for activation control
"""
from pynput import keyboard
from typing import Callable, Set, List
import threading
import logging

logger = logging.getLogger("LibertySTT")

class HotkeyListener:
    """Listens for hotkey combinations to control recording"""
    
    def __init__(self, 
                 start_callback: Callable = None,
                 stop_callback: Callable = None,
                 hotkey_config: str = "ctrl+shift"):
        """
        Initialize hotkey listener
        """
        self.start_callback = start_callback
        self.stop_callback = stop_callback
        
        # Define allowed keys for each modifier to be more flexible
        self.modifier_map = {
            'ctrl': {keyboard.Key.ctrl, keyboard.Key.ctrl_l, keyboard.Key.ctrl_r},
            'shift': {keyboard.Key.shift, keyboard.Key.shift_l, keyboard.Key.shift_r},
            'alt': {keyboard.Key.alt, keyboard.Key.alt_l, keyboard.Key.alt_r, keyboard.Key.alt_gr},
        }
        
        # Parse hotkey config (default: ctrl+shift)
        self.required_modifiers = set()
        parts = hotkey_config.lower().split('+')
        for part in parts:
            if part in self.modifier_map:
                self.required_modifiers.add(part)
        
        self.current_keys = set()
        self.is_active = False
        self.listener = None
        self.lock = threading.Lock()
        
    def _check_hotkey(self):
        """Check if all required modifiers are currently pressed"""
        # Map current physical keys to their modifier types
        active_modifiers = set()
        for key in self.current_keys:
            for mod_name, mod_keys in self.modifier_map.items():
                if key in mod_keys:
                    active_modifiers.add(mod_name)
        
        # Check if all required modifiers are present
        return self.required_modifiers.issubset(active_modifiers)

    def _on_press(self, key):
        """Handle key press events"""
        with self.lock:
            # Add key if not already there
            self.current_keys.add(key)
            
            # Debug log for all keys
            # logger.debug(f"Key pressed: {key}")
            
            if self._check_hotkey():
                if not self.is_active:
                    self.is_active = True
                    logger.info("Hotkey combination DETECTED - Starting recording")
                    if self.start_callback:
                        threading.Thread(target=self.start_callback, daemon=True).start()
    
    def _on_release(self, key):
        """Handle key release events"""
        with self.lock:
            # Remove key if present
            if key in self.current_keys:
                self.current_keys.remove(key)
            
            if self.is_active and not self._check_hotkey():
                # Add a small delay to avoid accidental releases
                # (some keyboards/drivers bounce modifier states)
                threading.Timer(0.1, self._confirm_release).start()

    def _confirm_release(self):
        """Re-check modifiers after a small delay to confirm release"""
        with self.lock:
            if self.is_active and not self._check_hotkey():
                self.is_active = False
                logger.info("Hotkey combination RELEASED - Stopping recording")
                if self.stop_callback:
                    # Don't call stop in a thread if it's already a thread
                    self.stop_callback()
    
    def start(self):
        """Start listening for hotkeys"""
        try:
            self.listener = keyboard.Listener(
                on_press=self._on_press,
                on_release=self._on_release
            )
            self.listener.start()
            logger.info(f"Hotkey listener started. Listening for: {'+'.join(self.required_modifiers)}")
        except Exception as e:
            logger.error(f"Failed to start hotkey listener: {e}")
            raise
    
    def stop(self):
        """Stop listening for hotkeys"""
        if self.listener:
            self.listener.stop()
            self.listener = None
        print("Hotkey listener stopped.")
    
    def is_running(self):
        """Check if listener is running"""
        return self.listener is not None and self.listener.running

