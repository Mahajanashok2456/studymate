"""Flashcard generation module using T5 model for question-answer generation."""

import logging
from typing import List, Dict, Any, Tuple
import streamlit as st
import re
import random
from src.utils.config import Config
from src.utils.helpers import clean_text, chunk_text

logger = logging.getLogger(__name__)

class FlashcardGenerator:
    """Generates flashcards from text content using T5 model."""
    
    def __init__(self):
        """Initialize flashcard generator."""
        self.model_config = Config.get_model_config('flashcard')
        self.model_name = self.model_config.get('model_name', 'valhalla/t5-small-qa-qg-hl')
        self.max_length = self.model_config.get('max_length', 512)
        self.temperature = self.model_config.get('temperature', 0.7)
        self.pipeline = None
        self.tokenizer = None
        
        # Initialize model
        self._load_model()
    
    def _load_model(self):
        """Initialize simple rule-based flashcard generation."""
        try:
            # Simple rule-based system - no models to load
            self.pipeline = "simple_flashcard"  # Placeholder
            self.tokenizer = None
            self.model = None
            logger.info("Initialized simple rule-based flashcard generation")
                
        except Exception as e:
            logger.error(f"Error initializing flashcard system: {str(e)}")
            st.error(f"Error initializing flashcard generation system: {str(e)}")
            raise
    
    def generate_flashcards_from_text(self, text: str, num_cards: int = 5) -> List[Dict[str, str]]:
        """Generate flashcards from text content.
        
        Args:
            text: Input text content
            num_cards: Number of flashcards to generate
            
        Returns:
            List of flashcard dictionaries with 'question' and 'answer' keys
        """
        try:
            if not text.strip():
                return []
            
            # Clean and chunk text
            cleaned_text = clean_text(text)
            chunks = chunk_text(cleaned_text, chunk_size=500, overlap=50)
            
            flashcards = []
            cards_per_chunk = max(1, num_cards // len(chunks))
            
            for chunk in chunks[:num_cards]:  # Limit chunks to avoid too many cards
                chunk_cards = self._generate_simple_cards_from_chunk(chunk, cards_per_chunk)
                flashcards.extend(chunk_cards)
                
                if len(flashcards) >= num_cards:
                    break
            
            return flashcards[:num_cards]
            
        except Exception as e:
            logger.error(f"Error generating flashcards: {str(e)}")
            return []
    
    def _generate_simple_cards_from_chunk(self, chunk: str, num_cards: int = 2) -> List[Dict[str, str]]:
        """Generate simple flashcards from a text chunk using rule-based approach.
        
        Args:
            chunk: Text chunk
            num_cards: Number of cards to generate from this chunk
            
        Returns:
            List of flashcard dictionaries
        """
        try:
            cards = []
            
            # Split chunk into sentences
            sentences = re.split(r'[.!?]+', chunk)
            sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
            
            if not sentences:
                return []
            
            # Generate cards by creating fill-in-the-blank questions
            for i in range(min(num_cards, len(sentences))):
                sentence = sentences[i]
                
                # Find important words (nouns, proper nouns, numbers)
                words = re.findall(r'\b[A-Z][a-z]+\b|\b\d+\b|\b[a-z]{4,}\b', sentence)
                
                if words:
                    # Pick a random important word to blank out
                    target_word = random.choice(words)
                    
                    # Create question by replacing the word with a blank
                    question = sentence.replace(target_word, "_____", 1)
                    answer = target_word
                    
                    # Make it more question-like
                    question = f"Fill in the blank: {question}"
                    
                    cards.append({
                        'question': question,
                        'answer': answer
                    })
            
            # If we don't have enough cards, create some simple Q&A
            while len(cards) < num_cards and sentences:
                sentence = random.choice(sentences)
                
                # Create simple "What is..." questions
                # Look for definitions or explanations
                if ' is ' in sentence or ' are ' in sentence:
                    parts = re.split(r' is | are ', sentence, 1)
                    if len(parts) == 2:
                        subject = parts[0].strip()
                        definition = parts[1].strip()
                        
                        question = f"What is {subject}?"
                        answer = definition
                        
                        cards.append({
                            'question': question,
                            'answer': answer
                        })
            
            return cards[:num_cards]
            
        except Exception as e:
            logger.error(f"Error generating simple cards from chunk: {str(e)}")
            return []
    
    def _generate_cards_from_chunk(self, chunk: str, num_cards: int = 2) -> List[Dict[str, str]]:
        """Generate flashcards from a text chunk.
        
        Args:
            chunk: Text chunk
            num_cards: Number of cards to generate from this chunk
            
        Returns:
            List of flashcard dictionaries
        """
        try:
            cards = []
            
            # Generate questions using the IBM Granite model
            for i in range(num_cards):
                # Create prompt for question generation
                question_prompt = f"Based on this text, generate a study question:\n\nText: {chunk[:300]}\n\nQuestion:"
                
                # Generate question
                question_result = self.pipeline(
                    question_prompt,
                    max_new_tokens=50,
                    num_return_sequences=1,
                    temperature=0.8,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id
                )
                
                if question_result:
                    generated_text = question_result[0]['generated_text']
                    question = generated_text[len(question_prompt):].strip()
                    
                    # Generate answer for the question
                    answer_prompt = f"Question: {question}\n\nBased on this context, provide a clear answer:\n\nContext: {chunk[:300]}\n\nAnswer:"
                    answer_result = self.pipeline(
                        answer_prompt,
                        max_new_tokens=100,
                        num_return_sequences=1,
                        temperature=0.7,
                        do_sample=True,
                        pad_token_id=self.tokenizer.eos_token_id
                    )
                    
                    if answer_result:
                        generated_answer = answer_result[0]['generated_text']
                        answer = generated_answer[len(answer_prompt):].strip()
                        
                        # Clean and validate
                        question = self._clean_question(question)
                        answer = self._clean_answer(answer)
                        
                        if self._validate_flashcard(question, answer):
                            cards.append({
                                'question': question,
                                'answer': answer,
                                'source_text': chunk[:100] + "..."
                            })
            
            return cards
            
        except Exception as e:
            logger.error(f"Error generating cards from chunk: {str(e)}")
            return []
    
    def _clean_question(self, question: str) -> str:
        """Clean and format generated question."""
        question = question.strip()
        
        # Remove common prefixes
        prefixes = ['question:', 'q:', 'Question:', 'Q:']
        for prefix in prefixes:
            if question.startswith(prefix):
                question = question[len(prefix):].strip()
        
        # Ensure question ends with question mark
        if not question.endswith('?'):
            question += '?'
        
        # Capitalize first letter
        if question:
            question = question[0].upper() + question[1:]
        
        return question
    
    def _clean_answer(self, answer: str) -> str:
        """Clean and format generated answer."""
        answer = answer.strip()
        
        # Remove common prefixes
        prefixes = ['answer:', 'a:', 'Answer:', 'A:']
        for prefix in prefixes:
            if answer.startswith(prefix):
                answer = answer[len(prefix):].strip()
        
        # Capitalize first letter
        if answer:
            answer = answer[0].upper() + answer[1:]
        
        return answer
    
    def _validate_flashcard(self, question: str, answer: str) -> bool:
        """Validate if flashcard is good quality."""
        # Basic validation rules
        if len(question) < 10 or len(question) > 200:
            return False
        
        if len(answer) < 5 or len(answer) > 300:
            return False
        
        # Check if question actually asks something
        question_words = ['what', 'how', 'why', 'when', 'where', 'who', 'which']
        if not any(word in question.lower() for word in question_words) and not question.endswith('?'):
            return False
        
        # Check if answer is not just repeating the question
        if question.lower().replace('?', '') in answer.lower():
            return False
        
        return True
    
    def generate_flashcards_from_chunks(self, chunks: List[Dict[str, Any]], num_cards: int = 10) -> List[Dict[str, str]]:
        """Generate flashcards from document chunks.
        
        Args:
            chunks: List of document chunks
            num_cards: Total number of flashcards to generate
            
        Returns:
            List of flashcard dictionaries
        """
        try:
            if not chunks:
                return []
            
            all_flashcards = []
            cards_per_chunk = max(1, num_cards // len(chunks))
            
            for chunk in chunks:
                chunk_text = chunk.get('content', '')
                if chunk_text:
                    chunk_cards = self._generate_cards_from_chunk(chunk_text, cards_per_chunk)
                    
                    # Add metadata to cards
                    for card in chunk_cards:
                        card['source_file'] = chunk.get('metadata', {}).get('file_name', 'Unknown')
                        card['chunk_id'] = chunk.get('chunk_id', 0)
                    
                    all_flashcards.extend(chunk_cards)
                    
                    if len(all_flashcards) >= num_cards:
                        break
            
            return all_flashcards[:num_cards]
            
        except Exception as e:
            logger.error(f"Error generating flashcards from chunks: {str(e)}")
            return []
    
    def create_flashcard_deck(self, flashcards: List[Dict[str, str]], deck_name: str) -> Dict[str, Any]:
        """Create a flashcard deck with metadata.
        
        Args:
            flashcards: List of flashcards
            deck_name: Name for the deck
            
        Returns:
            Flashcard deck dictionary
        """
        import datetime
        
        deck = {
            'name': deck_name,
            'created_at': datetime.datetime.now().isoformat(),
            'total_cards': len(flashcards),
            'cards': flashcards,
            'study_progress': {
                'studied_cards': 0,
                'correct_answers': 0,
                'total_reviews': 0
            }
        }
        
        return deck
    
    def get_study_session(self, deck: Dict[str, Any], session_size: int = 10) -> List[Dict[str, str]]:
        """Get cards for a study session.
        
        Args:
            deck: Flashcard deck
            session_size: Number of cards for the session
            
        Returns:
            List of cards for studying
        """
        cards = deck.get('cards', [])
        
        if len(cards) <= session_size:
            return cards
        
        # Simple selection - could be enhanced with spaced repetition
        import random
        return random.sample(cards, session_size)
    
    def update_study_progress(self, deck: Dict[str, Any], card_results: List[bool]) -> Dict[str, Any]:
        """Update study progress based on session results.
        
        Args:
            deck: Flashcard deck
            card_results: List of boolean results (True for correct, False for incorrect)
            
        Returns:
            Updated deck
        """
        progress = deck.get('study_progress', {})
        
        progress['total_reviews'] += len(card_results)
        progress['correct_answers'] += sum(card_results)
        progress['studied_cards'] = min(
            progress.get('studied_cards', 0) + len(card_results),
            len(deck.get('cards', []))
        )
        
        deck['study_progress'] = progress
        return deck
    
    def get_deck_stats(self, deck: Dict[str, Any]) -> Dict[str, Any]:
        """Get statistics for a flashcard deck.
        
        Args:
            deck: Flashcard deck
            
        Returns:
            Statistics dictionary
        """
        progress = deck.get('study_progress', {})
        total_cards = deck.get('total_cards', 0)
        
        stats = {
            'total_cards': total_cards,
            'studied_cards': progress.get('studied_cards', 0),
            'completion_rate': (progress.get('studied_cards', 0) / total_cards * 100) if total_cards > 0 else 0,
            'accuracy_rate': (progress.get('correct_answers', 0) / progress.get('total_reviews', 1) * 100),
            'total_reviews': progress.get('total_reviews', 0)
        }
        
        return stats