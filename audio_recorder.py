"""
Audio recording module for capturing speech
"""
import sounddevice as sd
import numpy as np
import logging
from typing import Optional, Callable
import threading
import queue

logger = logging.getLogger("LibertySTT")

class AudioRecorder:
    """Records audio from microphone with real-time monitoring"""
    
    def __init__(self, sample_rate: int = 16000, channels: int = 1):
        """
        Initialize audio recorder
        
        Args:
            sample_rate: Sample rate in Hz (16000 for Whisper)
            channels: Number of audio channels (1 for mono)
        """
        self.sample_rate = sample_rate
        self.channels = channels
        self.is_recording = False
        self.audio_queue = queue.Queue()
        self.recorded_frames = []
        self.stream = None
        
    def _audio_callback(self, indata, frames, time_info, status):
        """Callback for audio stream"""
        if status:
            logger.warning(f"Audio status: {status}")
        if self.is_recording:
            self.audio_queue.put(indata.copy())
    
    def start_recording(self):
        """Start recording audio"""
        try:
            self.is_recording = True
            self.recorded_frames = []
            self.audio_queue = queue.Queue()
            
            device_info = sd.query_devices(sd.default.device[0], 'input')
            logger.info(f"Starting InputStream on device: {device_info['name']} (index: {sd.default.device[0]})")
            
            # Start audio stream
            self.stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                callback=self._audio_callback,
                dtype=np.float32,
                blocksize=1024 # Explicit blocksize
            )
            self.stream.start()
            logger.info("InputStream started successfully.")
        except Exception as e:
            self.is_recording = False
            logger.error(f"Failed to start recording: {e}")
            import traceback
            logger.error(traceback.format_exc())
            raise RuntimeError(f"Could not start microphone: {e}")
    
    def stop_recording(self) -> np.ndarray:
        """
        Stop recording and return recorded audio
        
        Returns:
            Recorded audio as numpy array
        """
        self.is_recording = False
        
        # Stop stream
        if self.stream:
            try:
                self.stream.stop()
                self.stream.close()
            except Exception as e:
                logger.error(f"Error stopping stream: {e}")
            finally:
                self.stream = None
        
        # Collect remaining audio from queue
        while not self.audio_queue.empty():
            self.recorded_frames.append(self.audio_queue.get())
        
        if len(self.recorded_frames) == 0:
            logger.info("No audio data collected.")
            return np.array([], dtype=np.float32)
        
        audio_data = np.concatenate(self.recorded_frames, axis=0)
        
        # Convert to 1D array if needed
        if audio_data.ndim > 1:
            audio_data = audio_data.flatten()
        
        logger.info(f"Collected {len(audio_data)} samples.")
        return audio_data
    
    def get_available_devices(self):
        """Get list of available audio input devices"""
        try:
            devices = sd.query_devices()
            input_devices = []
            for i, device in enumerate(devices):
                if device['max_input_channels'] > 0:
                    input_devices.append({
                        'index': i,
                        'name': device['name'],
                        'channels': device['max_input_channels']
                    })
            return input_devices
        except Exception as e:
            logger.error(f"Error querying audio devices: {e}")
            return []
    
    def set_device(self, device_index: Optional[int] = None):
        """Set the audio input device"""
        try:
            if device_index is not None:
                sd.default.device = device_index
                logger.info(f"Audio device set to {device_index}")
        except Exception as e:
            logger.error(f"Error setting audio device: {e}")
            raise

