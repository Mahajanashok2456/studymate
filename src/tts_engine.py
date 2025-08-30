"""Simple and reliable Text-to-Speech engine using gTTS and Hugging Face models."""

import logging
import os
import io
import base64
import tempfile
from typing import Optional, Dict, Any
import requests
from gtts import gTTS
import pygame
import numpy as np

logger = logging.getLogger(__name__)

class TTSEngine:
    """Simple and reliable Text-to-Speech engine."""
    
    def __init__(self):
        """Initialize the TTS engine."""
        # Initialize pygame mixer for audio playback
        try:
            pygame.mixer.init()
            self.pygame_available = True
        except:
            self.pygame_available = False
            logger.warning("Pygame not available, using alternative audio methods")
        
        logger.info("TTS Engine initialized successfully")
    
    def _text_to_audio_gtts(self, text: str, language: str = "en", speed: float = 1.0) -> Optional[bytes]:
        """Convert text to speech using Google Text-to-Speech."""
        try:
            # Create gTTS object
            tts = gTTS(text=text, lang=language, slow=(speed < 0.8))
            
            # Save to bytes buffer
            audio_buffer = io.BytesIO()
            tts.write_to_fp(audio_buffer)
            audio_buffer.seek(0)
            
            return audio_buffer.getvalue()
            
        except Exception as e:
            logger.error(f"Error with gTTS: {str(e)}")
            return None
    

    
    def _audio_bytes_to_base64(self, audio_bytes: bytes) -> str:
        """Convert audio bytes to base64 string for web playback."""
        try:
            return base64.b64encode(audio_bytes).decode('utf-8')
        except Exception as e:
            logger.error(f"Error converting audio to base64: {str(e)}")
            return ""
    
    def _preprocess_text(self, text: str) -> str:
        """Preprocess text for TTS synthesis."""
        # Clean and prepare text
        text = text.strip()
        
        # Remove excessive whitespace
        import re
        text = re.sub(r'\s+', ' ', text)
        
        # Limit text length for better synthesis
        max_length = 500  # Optimal length for most TTS models
        if len(text) > max_length:
            # Try to cut at sentence boundary
            sentences = text.split('. ')
            truncated = ''
            for sentence in sentences:
                if len(truncated + sentence) <= max_length:
                    truncated += sentence + '. '
                else:
                    break
            text = truncated.strip()
            if not text.endswith('.'):
                text += '.'
        
        return text
    
    def synthesize_speech(self, text: str, language: str = "en", speed: float = 1.0) -> Optional[Dict[str, Any]]:
        """Synthesize speech from text using the best available method.
        
        Args:
            text: Text to synthesize
            language: Language code (e.g., 'en', 'es', 'fr')
            speed: Speech speed multiplier
            
        Returns:
            Dictionary containing audio data and metadata, or None if failed
        """
        # Preprocess text
        text = self._preprocess_text(text)
        
        if len(text.strip()) == 0:
            return None
        
        logger.info(f"Synthesizing speech for text: {text[:50]}...")
        
        # Use gTTS for speech synthesis
        logger.info("Trying gTTS for speech synthesis")
        audio_bytes = self._text_to_audio_gtts(text, language, speed)
        
        if audio_bytes:
            try:
                audio_base64 = self._audio_bytes_to_base64(audio_bytes)
                
                logger.info("Successfully generated speech using gTTS")
                return {
                    'audio_base64': audio_base64,
                    'sample_rate': 22050,
                    'duration': len(text.split()) * 0.6,  # Rough estimate
                    'text': text,
                    'language': language,
                    'speed': speed,
                    'model_used': 'gtts',
                    'use_browser_tts': False
                }
            except Exception as e:
                logger.error(f"Error processing gTTS response: {str(e)}")
        
        # Final fallback: Return data for browser-based TTS
        logger.info("Using browser-based TTS fallback")
        return {
            'use_browser_tts': True,
            'text': text,
            'language': language,
            'speed': speed,
            'audio_base64': None,
            'sample_rate': 22050,
            'duration': len(text.split()) * 0.5,  # Rough estimate
            'model_used': 'browser_fallback'
        }
    
    def is_available(self) -> bool:
        """Check if TTS engine is available."""
        return True  # Always available with fallbacks
    
    def get_supported_languages(self) -> list:
        """Get list of supported languages."""
        return [
            'en', 'es', 'fr', 'de', 'it', 'pt', 'ru', 'ja', 'ko', 'zh',
            'ar', 'hi', 'tr', 'pl', 'nl', 'sv', 'da', 'no', 'fi'
        ]