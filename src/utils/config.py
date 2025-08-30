import os
from typing import Dict, Any

class Config:
    """Configuration class for StudyMate application."""
    
    # AI Model configurations - Simple rule-based models
    CHATBOT_MODEL = "rule_based"
    FLASHCARD_MODEL = "rule_based"
    QUIZ_MODEL = "rule_based"
    SUMMARIZATION_MODEL = "extractive"
    FALLBACK_SUMMARIZATION_MODEL = "extractive"
    QA_OVER_PDFS_MODEL = "rule_based"
    FLASHCARD_QUIZ_MODEL = "rule_based"
    TRANSLATION_MODEL = "simple"
    SPEECH_TO_TEXT_MODEL = "simple"
    IMAGE_GENERATION_MODEL = "pil_based"
    
    # Text-to-Speech Model configurations
    TTS_MODEL = "gtts"
    TTS_VOCODER = "none"
    FALLBACK_TTS_MODEL = "gtts"
    
    # Device configuration
    DEVICE = "cuda" if os.environ.get("CUDA_AVAILABLE", "false").lower() == "true" else "cpu"
    
    # Data directory configuration
    DATA_DIR = "data"
    
    # Text processing settings
    MAX_CHUNK_LENGTH = 512
    MIN_CHUNK_LENGTH = 100
    CHUNK_OVERLAP = 50
    
    # Flashcard settings
    DEFAULT_FLASHCARDS_COUNT = 5
    MAX_FLASHCARDS_COUNT = 20
    MIN_QUESTION_LENGTH = 10
    MAX_QUESTION_LENGTH = 200
    MIN_ANSWER_LENGTH = 5
    MAX_ANSWER_LENGTH = 300
    
    # Quiz settings
    DEFAULT_QUIZ_QUESTIONS = 10
    MAX_QUIZ_QUESTIONS = 25
    QUIZ_TIME_PER_QUESTION = 2  # minutes
    MCQ_OPTIONS_COUNT = 4
    
    # Summarization settings
    DEFAULT_SUMMARY_RATIO = 0.3
    MIN_SUMMARY_LENGTH = 50
    MAX_SUMMARY_LENGTH = 500
    
    # Text-to-Speech settings
    TTS_SAMPLE_RATE = 16000
    TTS_MAX_LENGTH = 600
    TTS_DEFAULT_SPEAKER = 0
    TTS_SUPPORTED_LANGUAGES = ["en", "es", "fr", "de", "it", "pt", "ru", "ja", "ko", "zh", "hi", "te"]
    
    # File processing settings
    MAX_FILE_SIZE_MB = 10
    ALLOWED_FILE_TYPES = []  # Empty list means all file types are allowed
    PDF_CHUNK_SIZE = 1000
    PDF_CHUNK_OVERLAP = 200
    
    # Database settings
    DATABASE_PATH = "data/studymate.db"
    
    # Progress tracking settings
    PROGRESS_DIR = "data/progress"
    
    # Notes management settings
    NOTES_DIR = "data/notes"
    
    # Image generation settings
    IMAGES_DIR = "data/images"
    
    # Logging settings
    LOG_LEVEL = "INFO"
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    @classmethod
    def get_model_config(cls, model_type: str) -> Dict[str, Any]:
        """Get model-specific configuration.
        
        Args:
            model_type: Type of model (flashcard, quiz, summarization)
            
        Returns:
            Model configuration dictionary
        """
        configs = {
            'chatbot': {
                'model_name': cls.CHATBOT_MODEL,
                'max_length': 512,
                'temperature': 0.7,
                'do_sample': True,
                'num_return_sequences': 1
            },
            'flashcard': {
                'model_name': cls.FLASHCARD_QUIZ_MODEL,
                'max_length': 512,
                'temperature': 0.7,
                'do_sample': True,
                'num_return_sequences': 1
            },
            'quiz': {
                'model_name': cls.FLASHCARD_QUIZ_MODEL,
                'max_length': 512,
                'temperature': 0.7,
                'do_sample': True,
                'num_return_sequences': 1
            },
            'summarization': {
                'model_name': cls.SUMMARIZATION_MODEL,
                'fallback_model': cls.FALLBACK_SUMMARIZATION_MODEL,
                'max_length': 512,
                'min_length': 50,
                'do_sample': False
            },
            'qa_over_pdfs': {
                'model_name': cls.QA_OVER_PDFS_MODEL,
                'max_length': 512,
                'temperature': 0.3,
                'do_sample': True,
                'num_return_sequences': 1
            },
            'translation': {
                'model_name': cls.TRANSLATION_MODEL,
                'max_length': 512,
                'temperature': 0.3,
                'do_sample': True,
                'num_return_sequences': 1
            },
            'speech_to_text': {
                'model_name': cls.SPEECH_TO_TEXT_MODEL,
                'max_length': 1024
            },
            'tts': {
                'model_name': cls.TTS_MODEL,
                'vocoder': cls.TTS_VOCODER,
                'fallback_model': cls.FALLBACK_TTS_MODEL,
                'sample_rate': cls.TTS_SAMPLE_RATE,
                'max_length': cls.TTS_MAX_LENGTH,
                'default_speaker': cls.TTS_DEFAULT_SPEAKER
            }
        }
        
        return configs.get(model_type, {})
    
    @classmethod
    def get_device_config(cls) -> str:
        """Get device configuration for model loading."""
        return cls.DEVICE
    
    @classmethod
    def get_text_processing_config(cls) -> Dict[str, int]:
        """Get text processing configuration."""
        return {
            'max_chunk_length': cls.MAX_CHUNK_LENGTH,
            'min_chunk_length': cls.MIN_CHUNK_LENGTH,
            'chunk_overlap': cls.CHUNK_OVERLAP
        }