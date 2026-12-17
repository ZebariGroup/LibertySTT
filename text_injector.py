"""
System-wide text injection module
Types transcribed text into any active window
"""
from pynput.keyboard import Controller, Key
import time


class TextInjector:
    """Injects text into active window using keyboard simulation"""
    
    def __init__(self, typing_delay: float = 0.0):
        """
        Initialize text injector
        
        Args:
            typing_delay: Delay between keystrokes in seconds (0 for instant)
        """
        self.keyboard = Controller()
        self.typing_delay = typing_delay
    
    def type_text(self, text: str, instant: bool = True):
        """
        Type text into the currently active window
        
        Args:
            text: Text to type
            instant: If True, paste instantly; if False, simulate typing
        """
        if not text:
            return
        
        # Small delay to ensure the window is ready
        time.sleep(0.05)
        
        if instant:
            # Use clipboard for instant pasting (faster for long text)
            self._paste_text(text)
        else:
            # Simulate actual typing
            for char in text:
                self.keyboard.type(char)
                if self.typing_delay > 0:
                    time.sleep(self.typing_delay)
    
    def _paste_text(self, text: str):
        """
        Paste text using clipboard (faster method)
        Falls back to typing if clipboard fails
        """
        try:
            import pyperclip
            # Save current clipboard
            old_clipboard = pyperclip.paste()
            
            # Copy new text
            pyperclip.copy(text)
            time.sleep(0.01)
            
            # Paste with Ctrl+V
            with self.keyboard.pressed(Key.ctrl):
                self.keyboard.press('v')
                self.keyboard.release('v')
            
            time.sleep(0.05)
            
            # Restore old clipboard
            pyperclip.copy(old_clipboard)
        except Exception as e:
            # Fallback to typing if clipboard method fails
            print(f"Clipboard paste failed, using typing: {e}")
            for char in text:
                self.keyboard.type(char)
                if self.typing_delay > 0:
                    time.sleep(self.typing_delay)
    
    def press_enter(self):
        """Press Enter key"""
        self.keyboard.press(Key.enter)
        self.keyboard.release(Key.enter)
    
    def press_key(self, key):
        """Press any key"""
        self.keyboard.press(key)
        self.keyboard.release(key)





