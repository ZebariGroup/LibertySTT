import sys
import numpy as np
import logging
import os
import sounddevice as sd
from pathlib import Path
from PyQt5.QtCore import QThread, pyqtSignal, QObject
from PyQt5.QtWidgets import QMessageBox

from stt_engine import STTEngine
from audio_recorder import AudioRecorder
from text_injector import TextInjector
from hotkey_listener import HotkeyListener
from gui import create_gui
from config import Config

# Setup logging
log_dir = Path.home() / ".local" / "share" / "libertystt"
log_dir.mkdir(parents=True, exist_ok=True)
log_file = log_dir / "libertystt.log"

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("LibertySTT")

class STTWorker(QObject):
    """Worker for STT processing in separate thread"""
    
    finished = pyqtSignal(str)
    error = pyqtSignal(str)
    
    def __init__(self, stt_engine, audio_data):
        super().__init__()
        self.stt_engine = stt_engine
        self.audio_data = audio_data
    
    def run(self):
        """Process audio and emit result"""
        try:
            logger.info("Transcription started in worker thread...")
            text = self.stt_engine.transcribe(self.audio_data)
            self.finished.emit(text)
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            self.error.emit(str(e))


class LibertySTT(QObject):
    """Main application class coordinating all components"""
    
    status_signal = pyqtSignal(str)
    mini_log_signal = pyqtSignal(str)
    
    def __init__(self):
        """Initialize LibertySTT application"""
        super().__init__()
        logger.info("Initializing LibertySTT...")
        
        # Load configuration
        self.config = Config()
        
        # Create GUI
        self.app, self.window = create_gui(config=self.config)
        
        # Check if should start minimized
        if "--minimized" in sys.argv:
            self.window.hide()
            logger.info("Started minimized to tray.")
        else:
            self.window.show()
        
        # Initialize components
        try:
            logger.info("Initializing STT engine...")
            model_name = self.config.get("model", "base")
            self.stt_engine = STTEngine(model_name=model_name)
            
            logger.info("Initializing audio recorder...")
            self.recorder = AudioRecorder(sample_rate=self.config.get("sample_rate", 16000))
            
            logger.info("Initializing text injector...")
            self.update_text_injector()
            
            logger.info("Initializing hotkey listener...")
            self.hotkey_listener = HotkeyListener(
                start_callback=self.start_recording,
                stop_callback=self.stop_recording,
                hotkey_config=self.config.get("hotkey", "ctrl+shift")
            )
            
            # Test audio device once on startup
            try:
                test_input = sd.query_devices(kind='input')
                logger.info(f"Default input device: {test_input['name']}")
            except Exception as e:
                logger.error(f"Could not find default input device: {e}")
        except Exception as e:
            logger.error(f"Initialization error: {e}")
            QMessageBox.critical(None, "Initialization Error", f"Failed to start components: {e}")
            sys.exit(1)
        
        # Connect GUI signals
        self.window.model_changed.connect(self.change_model)
        self.window.auto_paste_changed.connect(self.change_auto_paste)
        self.window.quit_requested.connect(self.quit)
        self.window.record_pressed.connect(self.start_recording)
        self.window.record_released.connect(self.stop_recording)
        
        # Connect app signals to window slots
        self.status_signal.connect(self.handle_status_update)
        self.mini_log_signal.connect(self.window.update_mini_log)
        
        # State
        self.is_recording = False
        self.is_processing = False
        self.transcription_thread = None
        self.stt_worker = None
        
        logger.info("✓ LibertySTT initialized successfully!")

    def handle_status_update(self, status):
        """Handle status update signal"""
        if status == "recording":
            self.window.set_status_recording()
        elif status == "processing":
            self.window.set_status_processing()
        elif status == "ready":
            self.window.set_status_ready()
        elif status.startswith("error:"):
            self.window.set_status_error(status[6:])

    def update_text_injector(self):
        """Update text injector settings based on config"""
        typing_mode = self.config.get("typing_mode", "instant")
        typing_delay = 0 if typing_mode == "instant" else self.config.get("typing_delay", 0.01)
        self.text_injector = TextInjector(typing_delay=typing_delay)

    def change_auto_paste(self, enabled: bool):
        """Handle auto-paste setting change"""
        logger.info(f"Auto-paste changed to: {enabled}")
        self.config.set("auto_paste", enabled)
    
    def start_recording(self):
        """Start recording audio"""
        if self.is_processing:
            logger.warning("Still processing previous recording...")
            self.mini_log_signal.emit("Still processing...")
            return
        
        if not self.is_recording:
            self.is_recording = True
            # Thread-safe UI update
            self.status_signal.emit("recording")
            self.mini_log_signal.emit("Recording...")
            self.recorder.start_recording()
            logger.info("Recording started...")
    
    def stop_recording(self):
        """Stop recording and process audio"""
        if self.is_recording:
            self.is_recording = False
            logger.info("Recording stopped.")
            self.mini_log_signal.emit("Processing...")
            
            # Get recorded audio
            audio_data = self.recorder.stop_recording()
            
            # Check minimum length
            min_length = self.config.get("min_recording_length", 0.5)
            duration = len(audio_data) / self.config.get("sample_rate", 16000)
            
            if duration < min_length:
                logger.info(f"Recording too short ({duration:.2f}s), ignoring.")
                self.status_signal.emit("ready")
                self.mini_log_signal.emit(f"Too short ({duration:.2f}s)")
                return
            
            logger.info(f"Processing {duration:.2f}s of audio...")
            self.status_signal.emit("processing")
            self.is_processing = True
            
            # Process in background thread
            self.run_transcription_task(audio_data)
    
    def run_transcription_task(self, audio_data):
        """Run transcription in a separate QThread"""
        self.transcription_thread = QThread()
        self.stt_worker = STTWorker(self.stt_engine, audio_data)
        self.stt_worker.moveToThread(self.transcription_thread)
        
        # Connect signals
        self.transcription_thread.started.connect(self.stt_worker.run)
        self.stt_worker.finished.connect(self.on_transcription_finished)
        self.stt_worker.error.connect(self.on_transcription_error)
        self.stt_worker.finished.connect(self.transcription_thread.quit)
        self.stt_worker.error.connect(self.transcription_thread.quit)
        self.stt_worker.finished.connect(self.stt_worker.deleteLater)
        self.stt_worker.error.connect(self.stt_worker.deleteLater)
        self.transcription_thread.finished.connect(self.transcription_thread.deleteLater)
        
        self.transcription_thread.start()

    def on_transcription_finished(self, text):
        """Handle successful transcription"""
        self.is_processing = False
        if text:
            logger.info(f"Transcribed: {text}")
            self.window.show_transcription(text)
            self.mini_log_signal.emit("✓ Transcribed")
            
            # Inject text if auto_paste is enabled
            if self.config.get("auto_paste", True):
                typing_mode = self.config.get("typing_mode", "instant")
                self.text_injector.type_text(text, instant=(typing_mode == "instant"))
                logger.info("Text injected.")
        else:
            logger.info("No speech detected.")
            self.window.show_transcription("[No speech detected]")
            self.mini_log_signal.emit("No speech detected")
        
        self.window.set_status_ready()

    def on_transcription_error(self, error_msg):
        """Handle transcription error"""
        self.is_processing = False
        logger.error(f"Transcription failed: {error_msg}")
        self.window.set_status_error("Processing Error")
        self.window.show_transcription(f"Error: {error_msg}")
    
    def change_model(self, model_name: str):
        """Change Whisper model"""
        if self.is_recording or self.is_processing:
            logger.warning("Cannot change model while recording or processing")
            return
        
        try:
            logger.info(f"Changing model to '{model_name}'...")
            self.window.set_status_processing()
            # This is still blocking the UI thread, but model loading is infrequent
            # For TRUE prod-ready, this should also be threaded if models are large
            self.stt_engine.change_model(model_name)
            self.config.set("model", model_name)
            self.window.set_status_ready()
            logger.info(f"Model changed to '{model_name}'")
        except Exception as e:
            logger.error(f"Error changing model: {e}")
            self.window.set_status_error("Model Error")
    
    def run(self):
        """Start the application"""
        # Start hotkey listener
        self.hotkey_listener.start()
        
        logger.info("="*30)
        logger.info("LibertySTT is active!")
        logger.info("="*30)
        
        # Run Qt event loop
        sys.exit(self.app.exec_())
    
    def quit(self):
        """Quit the application"""
        logger.info("Shutting down LibertySTT...")
        
        if self.hotkey_listener:
            self.hotkey_listener.stop()
        
        self.window.hide()
        self.app.quit()
        logger.info("Goodbye!")
        sys.exit(0)


def main():
    """Main entry point"""
    try:
        app = LibertySTT()
        app.run()
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.critical(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
