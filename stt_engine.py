"""
Speech-to-Text Engine using Whisper
Fast and accurate STT processing
"""
import whisper
import torch
import numpy as np
import logging
from typing import Optional
import warnings

warnings.filterwarnings("ignore")
logger = logging.getLogger("LibertySTT")

class STTEngine:
    """Fast and accurate Speech-to-Text engine using Whisper"""
    
    def __init__(self, model_name: str = "base"):
        """
        Initialize STT engine with specified Whisper model
        """
        self.model_name = model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Loading Whisper model '{model_name}' on {self.device}...")
        
        try:
            self.model = whisper.load_model(model_name, device=self.device)
            logger.info(f"Model '{model_name}' loaded successfully on {self.device}!")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            if self.device == "cuda":
                logger.warning("Attempting to fallback to CPU...")
                self.device = "cpu"
                self.model = whisper.load_model(model_name, device=self.device)
                logger.info("Model loaded successfully on CPU fallback.")
            else:
                raise
        
    def transcribe(self, audio_data: np.ndarray, sample_rate: int = 16000) -> str:
        """
        Transcribe audio data to text
        """
        if audio_data is None or len(audio_data) == 0:
            return ""

        # Energy check - avoid processing pure silence/background noise
        energy = np.sqrt(np.mean(audio_data**2))
        logger.info(f"Audio energy: {energy:.6f}")
        if energy < 0.005: # Threshold for "too quiet"
            logger.info("Audio energy too low, skipping transcription.")
            return ""

        # Ensure audio is float32 and in range [-1, 1]
        if audio_data.dtype != np.float32:
            audio_data = audio_data.astype(np.float32)
        
        # Normalize if needed
        max_val = np.abs(audio_data).max()
        if max_val > 1.0:
            audio_data = audio_data / max_val
            
        # Resample to 16kHz if needed (Whisper requirement)
        if sample_rate != 16000:
            from scipy import signal
            num_samples = int(len(audio_data) * 16000 / sample_rate)
            audio_data = signal.resample(audio_data, num_samples)
        
        # Transcribe with optimized settings for speed
        try:
            logger.info(f"Whisper transcribing {len(audio_data)} samples...")
            result = self.model.transcribe(
                audio_data,
                language="en",
                fp16=(self.device == "cuda"),
                verbose=False,
                # Production optimizations
                task="transcribe",
                best_of=1, # Reduce computation
                beam_size=1, # Use greedy search for speed
                condition_on_previous_text=False, # Avoid loops/hallucinations on short clips
                initial_prompt="Transcribe the following speech clearly." # Give it a hint
            )
            text = result["text"].strip()
            logger.info(f"Whisper finished. Result: '{text}'")
            return text
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            raise
    
    def change_model(self, model_name: str):
        """Change to a different Whisper model"""
        if model_name == self.model_name:
            return
            
        logger.info(f"Changing model from '{self.model_name}' to '{model_name}'...")
        try:
            new_model = whisper.load_model(model_name, device=self.device)
            self.model = new_model
            self.model_name = model_name
            logger.info(f"Model changed to '{model_name}' successfully.")
        except Exception as e:
            logger.error(f"Failed to change model: {e}")
            raise
