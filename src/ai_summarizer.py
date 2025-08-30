"""Simple rule-based document summarization module."""

import logging
import re
from typing import List, Dict, Any, Optional
from collections import Counter
from src.utils.helpers import clean_text, chunk_text
from src.tts_engine import TTSEngine

logger = logging.getLogger(__name__)

class AISummarizer:
    """Simple rule-based document summarization."""
    
    def __init__(self):
        """Initialize the simple summarizer."""
        # Initialize TTS engine
        self.tts_engine = None
        self._load_tts_engine()
        
        # Summarization parameters
        self.max_chunk_length = 1000
        self.min_summary_length = 50
        self.max_summary_length = 300
        self.summary_ratio = 0.3  # Target summary length as ratio of original
        
        logger.info("Simple rule-based summarizer initialized")
    
    def _extract_key_sentences(self, text: str, num_sentences: int = 5) -> List[str]:
        """Extract key sentences using simple heuristics."""
        sentences = self._split_into_sentences(text)
        if len(sentences) <= num_sentences:
            return sentences
        
        # Score sentences based on simple criteria
        scored_sentences = []
        word_freq = self._get_word_frequency(text)
        
        for sentence in sentences:
            score = self._score_sentence(sentence, word_freq)
            scored_sentences.append((sentence, score))
        
        # Sort by score and return top sentences
        scored_sentences.sort(key=lambda x: x[1], reverse=True)
        return [sent[0] for sent in scored_sentences[:num_sentences]]
    
    def _get_word_frequency(self, text: str) -> Dict[str, int]:
        """Get word frequency for scoring."""
        words = re.findall(r'\b\w+\b', text.lower())
        # Filter out common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those'}
        filtered_words = [word for word in words if word not in stop_words and len(word) > 2]
        return Counter(filtered_words)
    
    def _score_sentence(self, sentence: str, word_freq: Dict[str, int]) -> float:
        """Score a sentence based on word frequency and other factors."""
        words = re.findall(r'\b\w+\b', sentence.lower())
        score = 0
        
        # Word frequency score
        for word in words:
            score += word_freq.get(word, 0)
        
        # Length bonus (prefer medium-length sentences)
        length = len(words)
        if 10 <= length <= 25:
            score += 5
        
        # Position bonus (first and last sentences often important)
        # This would need context from the calling function
        
        # Normalize by sentence length
        if length > 0:
            score = score / length
        
        return score

    
    def summarize_text(self, text: str, summary_type: str = "extractive", 
                      target_length: Optional[int] = None) -> Dict[str, Any]:
        """Summarize a given text.
        
        Args:
            text: Input text to summarize
            summary_type: Type of summary (extractive, abstractive, bullet_points)
            target_length: Target length for summary (optional)
            
        Returns:
            Dictionary containing summary and metadata
        """
        try:
            if not text or len(text.strip()) < 50:
                return {
                    'summary': text,
                    'original_length': len(text),
                    'summary_length': len(text),
                    'compression_ratio': 1.0,
                    'summary_type': summary_type,
                    'error': 'Text too short to summarize'
                }
            
            # Clean and prepare text
            cleaned_text = clean_text(text)
            original_length = len(cleaned_text)
            
            # Determine target summary length
            if target_length is None:
                target_length = max(
                    self.min_summary_length,
                    min(self.max_summary_length, int(original_length * self.summary_ratio))
                )
            
            if summary_type == "extractive":
                summary = self._extractive_summarization(cleaned_text, target_length)
            elif summary_type == "abstractive":
                summary = self._abstractive_summarization(cleaned_text, target_length)
            elif summary_type == "bullet_points":
                summary = self._bullet_point_summarization(cleaned_text, target_length)
            else:
                summary = self._abstractive_summarization(cleaned_text, target_length)
            
            summary_length = len(summary)
            compression_ratio = summary_length / original_length if original_length > 0 else 1.0
            
            return {
                'summary': summary,
                'original_length': original_length,
                'summary_length': summary_length,
                'compression_ratio': compression_ratio,
                'summary_type': summary_type,
                'target_length': target_length
            }
            
        except Exception as e:
            logger.error(f"Error in text summarization: {str(e)}")
            return {
                'summary': text[:500] + "..." if len(text) > 500 else text,
                'original_length': len(text),
                'summary_length': min(500, len(text)),
                'compression_ratio': min(500, len(text)) / len(text) if len(text) > 0 else 1.0,
                'summary_type': summary_type,
                'error': str(e)
            }
    
    def _load_tts_engine(self):
        """Load the TTS engine."""
        try:
            self.tts_engine = TTSEngine()
            logger.info("TTS engine loaded successfully")
        except Exception as e:
            logger.error(f"Error loading TTS engine: {str(e)}")
            self.tts_engine = None
    
    def generate_audio_summary(self, text: str, summary_type: str = "abstractive", 
                              target_length: Optional[int] = None) -> Dict[str, Any]:
        """Generate both text summary and audio version.
        
        Args:
            text: Input text to summarize
            summary_type: Type of summary (extractive, abstractive, bullet_points)
            target_length: Target length for summary (optional)
            
        Returns:
            Dictionary containing summary, audio file path, and metadata
        """
        try:
            # Generate text summary
            summary_result = self.summarize_text(text, summary_type, target_length)
            
            # Generate audio if TTS engine is available
            audio_file = None
            if self.tts_engine and summary_result.get('summary'):
                audio_file = self.tts_engine.text_to_speech(
                    summary_result['summary'],
                    voice_id="default",
                    speed=1.0
                )
            
            summary_result['audio_file'] = audio_file
            summary_result['has_audio'] = audio_file is not None
            
            return summary_result
            
        except Exception as e:
            logger.error(f"Error generating audio summary: {str(e)}")
            return {
                'summary': text[:500] + "..." if len(text) > 500 else text,
                'audio_file': None,
                'has_audio': False,
                'error': str(e)
            }
    
    def _abstractive_summarization(self, text: str, target_length: int) -> str:
        """Generate abstractive summary using simple rule-based approach."""
        try:
            return self._simple_text_summarization(text, target_length)
        
        except Exception as e:
            logger.error(f"Error in abstractive summarization: {str(e)}")
            # Fallback to extractive approach
            return self._extractive_summarization(text, target_length)
    
    def _extract_summary_from_generated(self, generated_text: str, prompt: str) -> str:
        """Extract the summary from the generated text by removing the prompt."""
        try:
            # Remove the original prompt from the generated text
            if prompt in generated_text:
                summary = generated_text.replace(prompt, '').strip()
            else:
                # Try to find the summary after "Summary:" marker
                if "Summary:" in generated_text:
                    summary = generated_text.split("Summary:")[-1].strip()
                else:
                    # Take the last part of the generated text
                    summary = generated_text.strip()
            
            # Clean up the summary
            summary = summary.replace('\n', ' ').strip()
            
            # Remove any remaining prompt artifacts
            if summary.startswith('Text:'):
                summary = ''
            
            return summary
        except:
            return ''
    
    def _extractive_summarization(self, text: str, target_length: int) -> str:
        """Generate extractive summary by selecting important sentences."""
        try:
            sentences = self._split_into_sentences(text)
            
            if len(sentences) <= 3:
                return text
            
            # Score sentences based on various factors
            sentence_scores = self._score_sentences(sentences, text)
            
            # Sort sentences by score and select top ones
            scored_sentences = list(zip(sentences, sentence_scores))
            scored_sentences.sort(key=lambda x: x[1], reverse=True)
            
            # Select sentences until target length is reached
            selected_sentences = []
            current_length = 0
            
            for sentence, score in scored_sentences:
                if current_length + len(sentence) <= target_length:
                    selected_sentences.append(sentence)
                    current_length += len(sentence)
                elif not selected_sentences:  # Ensure at least one sentence
                    selected_sentences.append(sentence[:target_length])
                    break
            
            # Sort selected sentences by their original order
            original_order = []
            for selected in selected_sentences:
                for i, original in enumerate(sentences):
                    if selected in original and i not in [x[1] for x in original_order]:
                        original_order.append((selected, i))
                        break
            
            original_order.sort(key=lambda x: x[1])
            summary = ' '.join([x[0] for x in original_order])
            
            return summary if summary else text[:target_length]
        
        except Exception as e:
            logger.error(f"Error in extractive summarization: {str(e)}")
            # Simple fallback: take first few sentences
            sentences = text.split('. ')[:5]
            return '. '.join(sentences) + '.'
    
    def _bullet_point_summarization(self, text: str, target_length: int) -> str:
        """Generate bullet point summary."""
        try:
            # First get an abstractive summary
            base_summary = self._abstractive_summarization(text, target_length)
            
            # Split into key points
            sentences = self._split_into_sentences(base_summary)
            
            # Convert to bullet points
            bullet_points = []
            for sentence in sentences:
                if len(sentence.strip()) > 10:
                    # Clean and format as bullet point
                    point = sentence.strip()
                    if not point.endswith('.'):
                        point += '.'
                    bullet_points.append(f"• {point}")
            
            return '\n'.join(bullet_points)
        
        except Exception as e:
            logger.error(f"Error in bullet point summarization: {str(e)}")
            # Fallback to simple bullet points from key sentences
            sentences = self._split_into_sentences(text)[:5]
            bullet_points = [f"• {s.strip()}" for s in sentences if len(s.strip()) > 10]
            return '\n'.join(bullet_points)
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences."""
        import re
        
        # Simple sentence splitting
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
        
        return sentences
    
    def _score_sentences(self, sentences: List[str], full_text: str) -> List[float]:
        """Score sentences for extractive summarization."""
        scores = []
        
        # Calculate word frequencies
        words = full_text.lower().split()
        word_freq = {}
        for word in words:
            word = word.strip('.,!?;:')
            if len(word) > 3:  # Ignore short words
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Score each sentence
        for sentence in sentences:
            score = 0
            sentence_words = sentence.lower().split()
            
            # Word frequency score
            for word in sentence_words:
                word = word.strip('.,!?;:')
                if word in word_freq:
                    score += word_freq[word]
            
            # Position score (earlier sentences get higher score)
            position_score = 1.0 / (sentences.index(sentence) + 1)
            score += position_score * 10
            
            # Length score (prefer medium-length sentences)
            length_score = 1.0 if 50 <= len(sentence) <= 200 else 0.5
            score *= length_score
            
            # Keyword score (sentences with common keywords)
            keywords = ['important', 'key', 'main', 'significant', 'crucial', 'essential']
            for keyword in keywords:
                if keyword in sentence.lower():
                    score += 5
            
            scores.append(score)
        
        return scores
    
    def summarize_document_sections(self, sections: Dict[str, str], 
                                  section_weights: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
        """Summarize different sections of a document with varying importance.
        
        Args:
            sections: Dictionary of section names and their content
            section_weights: Optional weights for different sections
            
        Returns:
            Dictionary containing section summaries and overall summary
        """
        try:
            if section_weights is None:
                section_weights = {
                    'introduction': 1.2,
                    'abstract': 1.5,
                    'conclusion': 1.3,
                    'summary': 1.4,
                    'results': 1.1,
                    'discussion': 1.1,
                    'methodology': 0.8,
                    'references': 0.3
                }
            
            section_summaries = {}
            all_summaries = []
            total_length = 0
            
            for section_name, content in sections.items():
                if not content or len(content.strip()) < 50:
                    continue
                
                # Calculate target length based on section weight
                weight = section_weights.get(section_name.lower(), 1.0)
                base_target = min(200, max(50, len(content) * 0.3))
                target_length = int(base_target * weight)
                
                # Summarize section
                section_result = self.summarize_text(
                    content, 
                    summary_type="abstractive",
                    target_length=target_length
                )
                
                section_summaries[section_name] = section_result
                all_summaries.append(section_result['summary'])
                total_length += len(content)
            
            # Create overall summary from section summaries
            combined_summaries = ' '.join(all_summaries)
            overall_target = min(400, max(100, total_length * 0.1))
            
            overall_summary = self.summarize_text(
                combined_summaries,
                summary_type="abstractive",
                target_length=overall_target
            )
            
            return {
                'section_summaries': section_summaries,
                'overall_summary': overall_summary,
                'total_sections': len(section_summaries),
                'total_original_length': total_length
            }
        
        except Exception as e:
            logger.error(f"Error in document section summarization: {str(e)}")
            return {
                'section_summaries': {},
                'overall_summary': {'summary': 'Error generating summary', 'error': str(e)},
                'total_sections': 0,
                'total_original_length': 0
            }
    
    def generate_key_points(self, text: str, num_points: int = 5) -> List[str]:
        """Extract key points from text.
        
        Args:
            text: Input text
            num_points: Number of key points to extract
            
        Returns:
            List of key points
        """
        try:
            # Get bullet point summary
            summary_result = self.summarize_text(
                text, 
                summary_type="bullet_points",
                target_length=min(500, len(text) * 0.4)
            )
            
            bullet_summary = summary_result['summary']
            
            # Extract individual points
            points = []
            for line in bullet_summary.split('\n'):
                line = line.strip()
                if line.startswith('•'):
                    point = line[1:].strip()
                    if len(point) > 10:
                        points.append(point)
            
            # If we don't have enough points, extract from sentences
            if len(points) < num_points:
                sentences = self._split_into_sentences(text)
                sentence_scores = self._score_sentences(sentences, text)
                
                # Get top sentences as additional points
                scored_sentences = list(zip(sentences, sentence_scores))
                scored_sentences.sort(key=lambda x: x[1], reverse=True)
                
                for sentence, score in scored_sentences:
                    if len(points) >= num_points:
                        break
                    if sentence not in [p.rstrip('.') for p in points]:
                        points.append(sentence)
            
            return points[:num_points]
        
        except Exception as e:
            logger.error(f"Error generating key points: {str(e)}")
            # Fallback: return first few sentences
            sentences = self._split_into_sentences(text)
            return sentences[:num_points]
    
    def get_summary_statistics(self, original_text: str, summary: str) -> Dict[str, Any]:
        """Calculate statistics about the summarization.
        
        Args:
            original_text: Original text
            summary: Generated summary
            
        Returns:
            Dictionary with statistics
        """
        try:
            original_words = len(original_text.split())
            summary_words = len(summary.split())
            original_sentences = len(self._split_into_sentences(original_text))
            summary_sentences = len(self._split_into_sentences(summary))
            
            return {
                'original_word_count': original_words,
                'summary_word_count': summary_words,
                'original_sentence_count': original_sentences,
                'summary_sentence_count': summary_sentences,
                'compression_ratio': summary_words / original_words if original_words > 0 else 0,
                'sentence_reduction': (original_sentences - summary_sentences) / original_sentences if original_sentences > 0 else 0,
                'original_char_count': len(original_text),
                'summary_char_count': len(summary)
            }
        
        except Exception as e:
            logger.error(f"Error calculating summary statistics: {str(e)}")
            return {
                'original_word_count': 0,
                'summary_word_count': 0,
                'compression_ratio': 0,
                'error': str(e)
            }
    
    def batch_summarize(self, texts: List[str], summary_type: str = "abstractive") -> List[Dict[str, Any]]:
        """Summarize multiple texts in batch.
        
        Args:
            texts: List of texts to summarize
            summary_type: Type of summary to generate
            
        Returns:
            List of summary results
        """
        results = []
        
        for i, text in enumerate(texts):
            try:
                logger.info(f"Summarizing text {i+1}/{len(texts)}")
                result = self.summarize_text(text, summary_type)
                result['text_index'] = i
                results.append(result)
            
            except Exception as e:
                logger.error(f"Error summarizing text {i+1}: {str(e)}")
                results.append({
                    'text_index': i,
                    'summary': text[:200] + "..." if len(text) > 200 else text,
                    'error': str(e)
                })
        
        return results
    
    def summarize_abstractive(self, text: str, target_length: Optional[int] = None) -> str:
        """Generate abstractive summary.
        
        Args:
            text: Input text to summarize
            target_length: Target length for summary
            
        Returns:
            Abstractive summary as string
        """
        result = self.summarize_text(text, "abstractive", target_length)
        return result.get('summary', '')
    
    def summarize_extractive(self, text: str, target_length: Optional[int] = None) -> str:
        """Generate extractive summary.
        
        Args:
            text: Input text to summarize
            target_length: Target length for summary
            
        Returns:
            Extractive summary as string
        """
        result = self.summarize_text(text, "extractive", target_length)
        return result.get('summary', '')
    
    def summarize_bullet_points(self, text: str, target_length: Optional[int] = None) -> str:
        """Generate bullet point summary.
        
        Args:
            text: Input text to summarize
            target_length: Target length for summary
            
        Returns:
            Bullet point summary as string
        """
        result = self.summarize_text(text, "bullet_points", target_length)
        return result.get('summary', '')
    
    def generate_summary(self, file_obj, summary_type: str = "abstractive", target_length: Optional[int] = None) -> str:
        """Generate summary from uploaded file object.
        
        Args:
            file_obj: Streamlit uploaded file object
            summary_type: Type of summary (extractive, abstractive, bullet_points)
            target_length: Target length for summary (optional)
            
        Returns:
            Generated summary as string
        """
        try:
            from src.file_processor import UniversalFileProcessor
            
            # Initialize universal file processor
            file_processor = UniversalFileProcessor()
            
            # Extract text from any supported file type
            text = file_processor.extract_text_from_uploaded_file(file_obj)
            file_obj.seek(0)  # Reset file pointer
            
            if not text or len(text.strip()) < 50:
                return "Unable to extract sufficient text from the document for summarization."
            
            # Generate summary using existing method
            result = self.summarize_text(text, summary_type, target_length)
            
            # Return just the summary text
            return result.get('summary', 'Error generating summary')
            
        except Exception as e:
            logger.error(f"Error generating summary from file: {str(e)}")
            return f"Error generating summary: {str(e)}"
    
    def summarize_by_complexity(self, text: str, complexity_level: str = "medium") -> Dict[str, Any]:
        """Generate summary based on complexity level.
        
        Args:
            text: Input text to summarize
            complexity_level: Complexity level ("basic", "medium", "advanced")
            
        Returns:
            Dictionary containing summary and metadata
        """
        try:
            # Define complexity parameters
            complexity_params = {
                "basic": {
                    "summary_type": "bullet_points",
                    "ratio": 0.15,
                    "min_length": 30,
                    "max_length": 150
                },
                "medium": {
                    "summary_type": "abstractive",
                    "ratio": 0.25,
                    "min_length": 50,
                    "max_length": 300
                },
                "advanced": {
                    "summary_type": "extractive",
                    "ratio": 0.35,
                    "min_length": 100,
                    "max_length": 500
                }
            }
            
            # Get parameters for the specified complexity level
            params = complexity_params.get(complexity_level, complexity_params["medium"])
            
            # Calculate target length based on complexity
            text_length = len(text)
            target_length = max(
                params["min_length"],
                min(params["max_length"], int(text_length * params["ratio"]))
            )
            
            # Generate summary
            result = self.summarize_text(
                text,
                summary_type=params["summary_type"],
                target_length=target_length
            )
            
            # Add complexity metadata
            result["complexity_level"] = complexity_level
            result["complexity_params"] = params
            
            return result
            
        except Exception as e:
            logger.error(f"Error in complexity-based summarization: {str(e)}")
            return {
                'summary': text[:200] + "..." if len(text) > 200 else text,
                'complexity_level': complexity_level,
                'error': str(e)
            }
    
    def _translate_text(self, text: str, target_language: str) -> str:
        """Translate text to target language using Google Translate.
        
        Args:
            text: Text to translate
            target_language: Target language code
            
        Returns:
            Translated text
        """
        try:
            if target_language == "en" or not text.strip():
                return text
            
            # Import Google Translate
            from googletrans import Translator
            
            # Language mapping for Google Translate
            language_codes = {
                "es": "es",    # Spanish
                "fr": "fr",    # French
                "de": "de",    # German
                "it": "it",    # Italian
                "pt": "pt",    # Portuguese
                "ru": "ru",    # Russian
                "zh": "zh",    # Chinese
                "ja": "ja",    # Japanese
                "ko": "ko",    # Korean
                "ar": "ar",    # Arabic
                "hi": "hi",    # Hindi
                "te": "te"     # Telugu
            }
            
            if target_language not in language_codes:
                logger.warning(f"Translation to {target_language} not supported, returning original text")
                return text
            
            # Initialize translator
            translator = Translator()
            
            # Split text into chunks if it's too long (Google Translate has limits)
            max_chunk_size = 4500  # Conservative limit
            if len(text) <= max_chunk_size:
                # Translate the entire text
                result = translator.translate(text, dest=target_language, src='en')
                return result.text
            else:
                # Split into sentences and translate in chunks
                sentences = text.split('. ')
                translated_chunks = []
                current_chunk = ""
                
                for sentence in sentences:
                    if len(current_chunk + sentence) < max_chunk_size:
                        current_chunk += sentence + ". "
                    else:
                        if current_chunk:
                            result = translator.translate(current_chunk.strip(), dest=target_language, src='en')
                            translated_chunks.append(result.text)
                        current_chunk = sentence + ". "
                
                # Translate the last chunk
                if current_chunk:
                    result = translator.translate(current_chunk.strip(), dest=target_language, src='en')
                    translated_chunks.append(result.text)
                
                return " ".join(translated_chunks)
                
        except Exception as e:
            logger.error(f"Error translating text to {target_language}: {str(e)}")
            # Fallback to original text with language indicator
            return f"[Translation to {target_language.upper()} failed] {text}"
    
    def _simple_text_summarization(self, text: str, target_length: int) -> str:
        """Simple text-based summarization fallback when AI models are unavailable.
        
        Args:
            text: Input text to summarize
            target_length: Target length for summary
            
        Returns:
            Simple extractive summary
        """
        try:
            # Split text into sentences
            sentences = [s.strip() for s in text.split('.') if s.strip()]
            
            if len(sentences) <= 3:
                return text
            
            # Calculate how many sentences to include based on target length
            avg_sentence_length = len(text) / len(sentences)
            target_sentences = max(2, min(len(sentences), int(target_length / avg_sentence_length)))
            
            # Simple scoring: prefer sentences with more words and avoid very short ones
            sentence_scores = []
            for i, sentence in enumerate(sentences):
                words = sentence.split()
                # Score based on word count, position (first and last sentences get bonus)
                score = len(words)
                if i == 0 or i == len(sentences) - 1:  # First or last sentence
                    score *= 1.2
                if len(words) < 5:  # Penalize very short sentences
                    score *= 0.5
                sentence_scores.append((score, i, sentence))
            
            # Sort by score and take top sentences
            sentence_scores.sort(reverse=True)
            selected_sentences = sentence_scores[:target_sentences]
            
            # Sort selected sentences by original order
            selected_sentences.sort(key=lambda x: x[1])
            
            # Join sentences
            summary = '. '.join([s[2] for s in selected_sentences])
            if not summary.endswith('.'):
                summary += '.'
            
            return summary
            
        except Exception as e:
            logger.error(f"Error in simple text summarization: {str(e)}")
            # Ultimate fallback - just truncate
            return text[:target_length] + "..." if len(text) > target_length else text
    
    def extract_key_terms(self, text: str, max_terms: int = 10) -> List[str]:
        """Extract key terms from text.
        
        Args:
            text: Input text
            max_terms: Maximum number of terms to extract
            
        Returns:
            List of key terms
        """
        try:
            # Simple keyword extraction based on word frequency
            import re
            from collections import Counter
            
            # Clean text and extract words
            cleaned_text = clean_text(text.lower())
            words = re.findall(r'\b[a-zA-Z]{3,}\b', cleaned_text)
            
            # Remove common stop words
            stop_words = {
                'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with',
                'by', 'from', 'up', 'about', 'into', 'through', 'during', 'before',
                'after', 'above', 'below', 'between', 'among', 'this', 'that', 'these',
                'those', 'was', 'were', 'been', 'have', 'has', 'had', 'will', 'would',
                'could', 'should', 'may', 'might', 'must', 'can', 'shall', 'are', 'is',
                'am', 'be', 'being', 'do', 'does', 'did', 'done', 'get', 'got', 'getting'
            }
            
            # Filter out stop words and short words
            filtered_words = [word for word in words if word not in stop_words and len(word) > 3]
            
            # Count word frequencies
            word_counts = Counter(filtered_words)
            
            # Get most common words
            key_terms = [word for word, count in word_counts.most_common(max_terms)]
            
            return key_terms
            
        except Exception as e:
            logger.error(f"Error extracting key terms: {str(e)}")
            return []
    
    def generate_summary_with_complexity(self, file_obj, complexity_level: str = "medium", language: str = "en") -> Dict[str, Any]:
        """Generate summary from uploaded file object with complexity levels.
        
        Args:
            file_obj: Streamlit uploaded file object
            complexity_level: Summary complexity ("basic", "medium", "advanced")
            language: Target language for summary ("en", "es", "fr", etc.)
            
        Returns:
            Dictionary containing summary and metadata
        """
        try:
            from src.file_processor import UniversalFileProcessor
            
            # Initialize universal file processor
            file_processor = UniversalFileProcessor()
            
            # Extract text from any supported file type
            text = file_processor.extract_text_from_uploaded_file(file_obj)
            file_obj.seek(0)  # Reset file pointer
            
            if not text or len(text.strip()) < 50:
                return {
                    'summary': "Document is too short to generate a meaningful summary.",
                    'complexity_level': complexity_level,
                    'language': language,
                    'error': 'Document too short'
                }
            
            # Generate summary based on complexity level
            result = self.summarize_by_complexity(text, complexity_level)
            result['language'] = language
            
            # Translate if needed (placeholder for now)
            if language != "en":
                result['summary'] = self._translate_text(result['summary'], language)
            
            return result
            
        except Exception as e:
            logger.error(f"Error generating summary with complexity: {str(e)}")
            return {
                'summary': f"Error generating summary: {str(e)}",
                'complexity_level': complexity_level,
                'language': language,
                'error': str(e)
            }
    
    def get_summary_stats(self, original_text: str, summary_text: str) -> Dict[str, Any]:
        """Get statistics about the summarization.
        
        Args:
            original_text: Original text
            summary_text: Summary text
            
        Returns:
            Dictionary with summarization statistics
        """
        try:
            original_length = len(original_text)
            summary_length = len(summary_text)
            
            # Count words
            original_words = len(original_text.split())
            summary_words = len(summary_text.split())
            
            # Count sentences
            original_sentences = len([s for s in original_text.split('.') if s.strip()])
            summary_sentences = len([s for s in summary_text.split('.') if s.strip()])
            
            # Calculate ratios
            compression_ratio = summary_length / original_length if original_length > 0 else 0
            word_reduction = (original_words - summary_words) / original_words if original_words > 0 else 0
            sentence_reduction = (original_sentences - summary_sentences) / original_sentences if original_sentences > 0 else 0
            
            return {
                'original_characters': original_length,
                'summary_characters': summary_length,
                'original_words': original_words,
                'summary_words': summary_words,
                'original_sentences': original_sentences,
                'summary_sentences': summary_sentences,
                'compression_ratio': round(compression_ratio, 3),
                'word_reduction_percentage': round(word_reduction * 100, 1),
                'sentence_reduction_percentage': round(sentence_reduction * 100, 1),
                'characters_saved': original_length - summary_length,
                'words_saved': original_words - summary_words
            }
            
        except Exception as e:
            logger.error(f"Error calculating summary stats: {str(e)}")
            return {
                'original_characters': len(original_text),
                'summary_characters': len(summary_text),
                'compression_ratio': 0,
                'error': str(e)
            }