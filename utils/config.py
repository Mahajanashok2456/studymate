"""Configuration settings for StudyMate application."""

import os
from pathlib import Path

class Config:
    """Configuration class for StudyMate."""
    
    # API Keys (removed for simplified deployment)
    
    # Model configurations (simplified for local deployment)
    MODELS = {
        "chat_bot": "rule_based",
        "summarization": "extractive",
        "qa_over_pdfs": "rule_based",
        "flashcards_quiz": "rule_based",
        "translation": "simple",
        "speech_to_text": "simple",
        "text_to_speech": "gtts",
        "embeddings": "tfidf"
    }
    
    # File paths
    BASE_DIR = Path(__file__).parent.parent
    DATA_DIR = BASE_DIR / "data"
    UPLOADS_DIR = DATA_DIR / "uploads"
    VECTOR_DB_DIR = DATA_DIR / "vector_db"
    NOTES_DIR = DATA_DIR / "notes"
    PROGRESS_DIR = DATA_DIR / "progress"
    
    # PDF processing settings
    PDF_CHUNK_SIZE = 1000
    PDF_CHUNK_OVERLAP = 200
    
    # Vector store settings
    VECTOR_DIMENSION = 1000  # for TF-IDF vectors
    INDEX_TYPE = "tfidf"  # TF-IDF based similarity
    
    # Q&A settings
    MAX_CONTEXT_LENGTH = 4000
    TEMPERATURE = 0.7
    MAX_TOKENS = 512
    
    # Flashcard settings
    FLASHCARDS_PER_CHUNK = 3
    MIN_QUESTION_LENGTH = 10
    MAX_QUESTION_LENGTH = 200
    
    # Quiz settings
    QUIZ_QUESTIONS_COUNT = 10
    QUIZ_DIFFICULTY_LEVELS = ["easy", "medium", "hard"]
    
    # Progress tracking
    PROGRESS_UPDATE_INTERVAL = 300  # seconds
    
    # Image generation settings
    IMAGE_WIDTH = 512
    IMAGE_HEIGHT = 512
    IMAGE_STEPS = 20
    
    @classmethod
    def create_directories(cls):
        """Create necessary directories if they don't exist."""
        directories = [
            cls.DATA_DIR,
            cls.UPLOADS_DIR,
            cls.VECTOR_DB_DIR,
            cls.NOTES_DIR,
            cls.PROGRESS_DIR
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def get_model_config(cls, model_type: str) -> str:
        """Get model configuration by type."""
        return cls.MODELS.get(model_type, "")
    
    @classmethod
    def setup_environment(cls):
        """Setup environment variables."""
        os.environ["TOKENIZERS_PARALLELISM"] = "false"