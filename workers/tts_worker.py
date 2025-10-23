from typing import Dict, Any
import asyncio
import logging
import os
import torch
from TTS.api import TTS
import soundfile as sf
import numpy as np

logger = logging.getLogger(__name__)


class TTSWorker:
    """Text-to-Speech worker using Coqui TTS"""
    
    def __init__(self):
        self.model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
    
    async def initialize(self):
        """Initialize TTS model"""
        try:
            from config.settings import settings
            
            logger.info("Loading TTS model...")
            self.model = TTS(settings.tts_model_name).to(self.device)
            logger.info("TTS model loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading TTS model: {str(e)}")
            raise
    
    async def process(self, session_id: str, session_data: Dict[str, Any]):
        """Process TTS for a session"""
        try:
            if not self.model:
                await self.initialize()
            
            script = session_data["script"]
            
            # Generate speech
            logger.info(f"Generating speech for session {session_id}")
            
            # Create output directory
            output_dir = os.path.join("data", "temp", session_id)
            os.makedirs(output_dir, exist_ok=True)
            
            # Generate audio file
            audio_path = os.path.join(output_dir, "speech.wav")
            
            # Use TTS to generate speech
            wav = self.model.tts(script)
            
            # Save audio file
            sf.write(audio_path, wav, 22050)
            
            # Generate phoneme timings (simplified)
            phoneme_timings = await self._generate_phoneme_timings(script, len(wav) / 22050)
            
            # Save timings
            timings_path = os.path.join(output_dir, "phoneme_timings.json")
            import json
            with open(timings_path, "w") as f:
                json.dump(phoneme_timings, f)
            
            # Update session data
            session_data["audio_path"] = audio_path
            session_data["phoneme_timings"] = phoneme_timings
            session_data["audio_duration"] = len(wav) / 22050
            
            logger.info(f"TTS processing completed for session {session_id}")
            
        except Exception as e:
            logger.error(f"Error in TTS processing: {str(e)}")
            raise
    
    async def _generate_phoneme_timings(self, text: str, duration: float) -> list:
        """Generate phoneme timings for lip sync"""
        # Simplified phoneme timing generation
        # In production, use Montreal Forced Alignment or similar
        
        words = text.split()
        word_count = len(words)
        time_per_word = duration / word_count if word_count > 0 else duration
        
        timings = []
        current_time = 0.0
        
        for word in words:
            word_duration = time_per_word
            timings.append({
                "word": word,
                "start": current_time,
                "end": current_time + word_duration,
                "phonemes": self._word_to_phonemes(word)
            })
            current_time += word_duration
        
        return timings
    
    def _word_to_phonemes(self, word: str) -> list:
        """Convert word to phonemes (simplified)"""
        # This is a very simplified phoneme mapping
        # In production, use espeak or similar
        phoneme_map = {
            "a": ["AH"],
            "e": ["EH"],
            "i": ["IH"],
            "o": ["OW"],
            "u": ["UH"],
            "hello": ["HH", "EH", "L", "OW"],
            "world": ["W", "ER", "L", "D"]
        }
        
        word_lower = word.lower()
        if word_lower in phoneme_map:
            return phoneme_map[word_lower]
        
        # Default phonemes for unknown words
        return ["AH"] * len(word)
