"""Quiz generation module for creating multiple choice and other quiz types."""

import logging
import random
import re
from typing import List, Dict, Any, Optional
import streamlit as st
from src.utils.config import Config
from src.utils.helpers import clean_text, chunk_text

logger = logging.getLogger(__name__)

class QuizGenerator:
    """Generates quizzes from text content."""
    
    def __init__(self):
        """Initialize quiz generator."""
        self.model_config = Config.get_model_config('quiz')
        self.max_length = self.model_config.get('max_length', 512)
        self.temperature = self.model_config.get('temperature', 0.7)
        
        # Simple rule-based generator - no external models needed
        logger.info("Using simple rule-based quiz generator")
    
    def _extract_key_sentences(self, text: str) -> List[str]:
        """Extract key sentences from text for quiz generation."""
        # Split into sentences
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
        
        # Filter for sentences that are likely to contain important information
        key_sentences = []
        for sentence in sentences:
            # Look for sentences with numbers, proper nouns, or key terms
            if (any(char.isdigit() for char in sentence) or 
                any(word[0].isupper() for word in sentence.split()[1:]) or
                any(keyword in sentence.lower() for keyword in ['is', 'are', 'was', 'were', 'can', 'will', 'should'])):
                key_sentences.append(sentence)
        
        return key_sentences[:10]  # Return top 10 sentences
    
    def _create_simple_question(self, sentence: str) -> tuple[str, str]:
        """Create a simple question from a sentence."""
        sentence = sentence.strip()
        
        # Look for numbers, dates, names, or key facts
        words = sentence.split()
        
        # Find potential answers (numbers, capitalized words, etc.)
        potential_answers = []
        for word in words:
            if word[0].isupper() and len(word) > 2:  # Proper nouns
                potential_answers.append(word)
            elif any(char.isdigit() for char in word):  # Numbers/dates
                potential_answers.append(word)
        
        if not potential_answers:
            return "", ""
        
        # Pick a random answer
        correct_answer = random.choice(potential_answers)
        
        # Create question by replacing the answer with a blank
        question = sentence.replace(correct_answer, "_____")
        question = f"Fill in the blank: {question}"
        
        return question, correct_answer
    
    def generate_multiple_choice_quiz(self, chunks, num_questions: int = 10, difficulty: str = "medium") -> Dict[str, Any]:
        """Generate multiple choice quiz from document chunks or text.
        
        Args:
            chunks: List of document chunks or text string
            num_questions: Number of questions to generate
            
        Returns:
            Quiz dictionary
        """
        try:
            questions = []
            
            # Convert text to chunks if needed
            if isinstance(chunks, str):
                chunks = self._text_to_chunks(chunks)
            
            # Select chunks for questions
            selected_chunks = self._select_chunks_for_quiz(chunks, num_questions)
            
            for i, chunk in enumerate(selected_chunks):
                question = self._generate_mcq_from_chunk(chunk, i + 1)
                if question:
                    questions.append(question)
            
            quiz = {
                'title': 'Generated Quiz',
                'type': 'multiple_choice',
                'questions': questions,
                'total_questions': len(questions),
                'time_limit': len(questions) * 2,  # 2 minutes per question
                'created_at': self._get_timestamp()
            }
            
            return quiz
            
        except Exception as e:
            logger.error(f"Error generating multiple choice quiz: {str(e)}")
            return {'questions': [], 'error': str(e)}
    
    def _text_to_chunks(self, text: str) -> List[Dict[str, Any]]:
        """Convert text string to chunks format."""
        # Split text into chunks of reasonable size
        chunk_size = 500
        chunks = []
        
        for i in range(0, len(text), chunk_size):
            chunk_text = text[i:i + chunk_size]
            if chunk_text.strip():
                chunks.append({
                    'content': chunk_text.strip(),
                    'chunk_id': i // chunk_size,
                    'source': 'text_input'
                })
        
        return chunks
    
    def _select_chunks_for_quiz(self, chunks: List[Dict[str, Any]], num_questions: int) -> List[Dict[str, Any]]:
        """Select appropriate chunks for quiz generation."""
        if len(chunks) <= num_questions:
            return chunks
        
        # Select chunks with good content length
        good_chunks = []
        for chunk in chunks:
            content = chunk.get('content', '')
            if 100 <= len(content) <= 1000:  # Good length for questions
                good_chunks.append(chunk)
        
        if len(good_chunks) >= num_questions:
            return random.sample(good_chunks, num_questions)
        else:
            return good_chunks + random.sample(
                [c for c in chunks if c not in good_chunks],
                num_questions - len(good_chunks)
            )
    
    def _generate_mcq_from_chunk(self, chunk: Dict[str, Any], question_num: int) -> Optional[Dict[str, Any]]:
        """Generate a multiple choice question from a chunk using simple rules."""
        try:
            content = chunk.get('content', '')
            if not content:
                return None
            
            # Extract key sentences
            key_sentences = self._extract_key_sentences(content)
            if not key_sentences:
                return None
            
            # Pick a random sentence to create a question from
            selected_sentence = random.choice(key_sentences)
            
            # Generate question and answer using simple rules
            question_text, correct_answer = self._create_simple_question(selected_sentence)
            if not question_text or not correct_answer:
                return None
            
            # Generate distractors
            distractors = self._generate_simple_distractors(content, correct_answer, 3)
            options = [correct_answer] + distractors
            random.shuffle(options)
            
            # Find correct answer index
            correct_index = 0
            for i, option in enumerate(options):
                if option.strip().lower() == correct_answer.strip().lower():
                    correct_index = i
                    break
            

            
            mcq = {
                'id': question_num,
                'question': question_text,
                'options': options,
                'correct_answer': correct_index,
                'explanation': f"Based on the content: {content[:200]}...",
                'source_chunk': chunk.get('chunk_id', 0),
                'source_file': chunk.get('metadata', {}).get('file_name', 'Unknown')
            }
            
            return mcq
            
        except Exception as e:
            logger.error(f"Error generating MCQ from chunk: {str(e)}")
            return None
    
    def _parse_generated_quiz(self, generated_text: str, prompt: str) -> Optional[Dict[str, Any]]:
        """Parse the generated quiz text to extract question, options, and correct answer."""
        try:
            # Remove the original prompt from the generated text
            if prompt in generated_text:
                generated_text = generated_text.replace(prompt, '').strip()
            
            lines = generated_text.split('\n')
            question = ''
            options = []
            correct_answer = ''
            
            current_section = 'question'
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # Look for question
                if current_section == 'question' and not line.startswith(('A)', 'B)', 'C)', 'D)', 'A.', 'B.', 'C.', 'D.')):
                    if question:
                        question += ' ' + line
                    else:
                        question = line
                
                # Look for options
                elif line.startswith(('A)', 'B)', 'C)', 'D)', 'A.', 'B.', 'C.', 'D.')):
                    current_section = 'options'
                    option_text = line[2:].strip()  # Remove A), B), etc.
                    if option_text:
                        options.append(option_text)
                
                # Look for correct answer indication
                elif 'correct' in line.lower() or 'answer' in line.lower():
                    if 'A' in line:
                        correct_answer = options[0] if len(options) > 0 else ''
                    elif 'B' in line:
                        correct_answer = options[1] if len(options) > 1 else ''
                    elif 'C' in line:
                        correct_answer = options[2] if len(options) > 2 else ''
                    elif 'D' in line:
                        correct_answer = options[3] if len(options) > 3 else ''
            
            if question and len(options) >= 4 and correct_answer:
                return {
                    'question': question,
                    'options': options,
                    'correct_answer': correct_answer
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error parsing generated quiz: {str(e)}")
            return None
    
    def _generate_simple_answer(self, content: str, question: str) -> str:
        """Generate a simple answer for a question based on content."""
        try:
            # Extract key phrases from content
            sentences = content.split('.')
            for sentence in sentences:
                if len(sentence.strip()) > 20:  # Reasonable length
                    words = sentence.strip().split()
                    if len(words) > 3:
                        return ' '.join(words[:5])  # Take first few words
            return "Based on the text"
        except:
            return "Answer from content"
    
    def _generate_simple_distractors(self, content: str, correct_answer: str, num_distractors: int) -> List[str]:
        """Generate simple distractors for multiple choice questions."""
        distractors = []
        words = content.split()
        
        # Find similar words/phrases as distractors
        for word in words:
            if (len(word) > 2 and 
                word != correct_answer and 
                word not in distractors and
                len(distractors) < num_distractors):
                
                # Add capitalized words (names, places)
                if word[0].isupper():
                    distractors.append(word)
                # Add numbers if correct answer is a number
                elif any(char.isdigit() for char in correct_answer) and any(char.isdigit() for char in word):
                    distractors.append(word)
        
        # Fill remaining slots with generic distractors
        generic_distractors = ["None of the above", "All of the above", "Cannot be determined", "Not mentioned"]
        while len(distractors) < num_distractors:
            for generic in generic_distractors:
                if generic not in distractors and len(distractors) < num_distractors:
                    distractors.append(generic)
                    break
            else:
                break
        
        return distractors[:num_distractors]
    
    def _generate_distractors(self, content: str, correct_answer: str, num_distractors: int) -> List[str]:
        """Generate plausible wrong answers."""
        distractors = []
        
        try:
            # Generate simple distractors based on content
            sentences = content.split('.')
            for sentence in sentences:
                if len(sentence.strip()) > 20 and sentence.strip() != correct_answer:
                    words = sentence.strip().split()
                    if len(words) > 3:
                        distractor = ' '.join(words[:4])
                        if distractor not in distractors and distractor != correct_answer:
                            distractors.append(distractor)
                            if len(distractors) >= num_distractors:
                                break
            
            # Fill remaining with generic distractors if needed
            generic_distractors = [
                "None of the above",
                "All of the above", 
                "Not mentioned in the text",
                "Cannot be determined",
                "Insufficient information",
                "Multiple correct answers"
            ]
            
            while len(distractors) < num_distractors:
                for generic in generic_distractors:
                    if generic not in distractors and len(distractors) < num_distractors:
                        distractors.append(generic)
                        break
                else:
                    break
            
        except Exception as e:
            logger.error(f"Error generating distractors: {str(e)}")
            # Fallback distractors
            distractors = ["Option A", "Option B", "Option C"][:num_distractors]
        
        return distractors[:num_distractors]
    
    def _clean_question(self, question: str) -> str:
        """Clean generated question."""
        question = question.strip()
        
        # Remove prefixes
        prefixes = ['question:', 'q:', 'Question:', 'Q:']
        for prefix in prefixes:
            if question.startswith(prefix):
                question = question[len(prefix):].strip()
        
        # Ensure question mark
        if not question.endswith('?'):
            question += '?'
        
        # Capitalize
        if question:
            question = question[0].upper() + question[1:]
        
        return question
    
    def _clean_answer(self, answer: str) -> str:
        """Clean generated answer."""
        answer = answer.strip()
        
        # Remove prefixes
        prefixes = ['answer:', 'a:', 'Answer:', 'A:']
        for prefix in prefixes:
            if answer.startswith(prefix):
                answer = answer[len(prefix):].strip()
        
        # Capitalize
        if answer:
            answer = answer[0].upper() + answer[1:]
        
        return answer
    
    def generate_true_false_quiz(self, chunks, num_questions: int = 10, difficulty: str = "medium") -> Dict[str, Any]:
        """Generate true/false quiz from chunks or text."""
        try:
            questions = []
            
            # Convert text to chunks if needed
            if isinstance(chunks, str):
                chunks = self._text_to_chunks(chunks)
            
            selected_chunks = self._select_chunks_for_quiz(chunks, num_questions)
            
            for i, chunk in enumerate(selected_chunks):
                question = self._generate_tf_from_chunk(chunk, i + 1)
                if question:
                    questions.append(question)
            
            quiz = {
                'title': 'True/False Quiz',
                'type': 'true_false',
                'questions': questions,
                'total_questions': len(questions),
                'time_limit': len(questions) * 1,  # 1 minute per question
                'created_at': self._get_timestamp()
            }
            
            return quiz
            
        except Exception as e:
            logger.error(f"Error generating true/false quiz: {str(e)}")
            return {'questions': [], 'error': str(e)}
    
    def _generate_tf_from_chunk(self, chunk: Dict[str, Any], question_num: int) -> Optional[Dict[str, Any]]:
        """Generate true/false question from chunk."""
        try:
            content = chunk.get('content', '')
            
            # Generate a statement
            statement_prompt = f"generate true statement: {content[:400]}"
            result = self.pipeline(statement_prompt, max_length=100, num_return_sequences=1)
            
            if not result:
                return None
            
            statement = self._clean_answer(result[0]['generated_text'])
            
            # Randomly make it true or false
            is_true = random.choice([True, False])
            
            if not is_true:
                # Modify statement to make it false
                false_prompt = f"make this false: {statement}"
                false_result = self.pipeline(false_prompt, max_length=100, num_return_sequences=1)
                if false_result:
                    statement = self._clean_answer(false_result[0]['generated_text'])
            
            tf_question = {
                'id': question_num,
                'statement': statement,
                'correct_answer': is_true,
                'explanation': f"Based on: {content[:200]}...",
                'source_chunk': chunk.get('chunk_id', 0),
                'source_file': chunk.get('metadata', {}).get('file_name', 'Unknown')
            }
            
            return tf_question
            
        except Exception as e:
            logger.error(f"Error generating T/F question: {str(e)}")
            return None
    
    def generate_fill_blank_quiz(self, chunks: List[Dict[str, Any]], num_questions: int = 10) -> Dict[str, Any]:
        """Generate fill-in-the-blank quiz."""
        try:
            questions = []
            selected_chunks = self._select_chunks_for_quiz(chunks, num_questions)
            
            for i, chunk in enumerate(selected_chunks):
                question = self._generate_fill_blank_from_chunk(chunk, i + 1)
                if question:
                    questions.append(question)
            
            quiz = {
                'title': 'Fill in the Blanks Quiz',
                'type': 'fill_blank',
                'questions': questions,
                'total_questions': len(questions),
                'time_limit': len(questions) * 2,
                'created_at': self._get_timestamp()
            }
            
            return quiz
            
        except Exception as e:
            logger.error(f"Error generating fill blank quiz: {str(e)}")
            return {'questions': [], 'error': str(e)}
    
    def _generate_fill_blank_from_chunk(self, chunk: Dict[str, Any], question_num: int) -> Optional[Dict[str, Any]]:
        """Generate fill-in-the-blank question."""
        try:
            content = chunk.get('content', '')
            sentences = content.split('. ')
            
            if len(sentences) < 2:
                return None
            
            # Select a sentence with important words
            selected_sentence = random.choice(sentences[:5])  # Use first few sentences
            words = selected_sentence.split()
            
            if len(words) < 5:
                return None
            
            # Remove a key word (noun, verb, adjective)
            import re
            key_words = [w for w in words if len(w) > 4 and re.match(r'^[A-Za-z]+$', w)]
            
            if not key_words:
                return None
            
            blank_word = random.choice(key_words)
            question_text = selected_sentence.replace(blank_word, "_____")
            
            fill_question = {
                'id': question_num,
                'question': question_text,
                'correct_answer': blank_word.lower(),
                'explanation': f"From the text: {selected_sentence}",
                'source_chunk': chunk.get('chunk_id', 0),
                'source_file': chunk.get('metadata', {}).get('file_name', 'Unknown')
            }
            
            return fill_question
            
        except Exception as e:
            logger.error(f"Error generating fill blank question: {str(e)}")
            return None
    
    def evaluate_quiz_answers(self, quiz: Dict[str, Any], user_answers: List[Any]) -> Dict[str, Any]:
        """Evaluate user answers and return results."""
        try:
            questions = quiz.get('questions', [])
            quiz_type = quiz.get('type', 'multiple_choice')
            
            if len(user_answers) != len(questions):
                return {'error': 'Answer count mismatch'}
            
            correct_count = 0
            results = []
            
            for i, (question, user_answer) in enumerate(zip(questions, user_answers)):
                if quiz_type == 'multiple_choice':
                    correct = user_answer == question.get('correct_answer')
                elif quiz_type == 'true_false':
                    correct = user_answer == question.get('correct_answer')
                elif quiz_type == 'fill_blank':
                    correct = str(user_answer).lower().strip() == question.get('correct_answer', '').lower()
                else:
                    correct = False
                
                if correct:
                    correct_count += 1
                
                results.append({
                    'question_id': question.get('id', i),
                    'user_answer': user_answer,
                    'correct_answer': question.get('correct_answer'),
                    'is_correct': correct,
                    'explanation': question.get('explanation', '')
                })
            
            score = (correct_count / len(questions)) * 100 if questions else 0
            
            evaluation = {
                'score': score,
                'correct_answers': correct_count,
                'total_questions': len(questions),
                'results': results,
                'grade': self._get_letter_grade(score),
                'completed_at': self._get_timestamp()
            }
            
            return evaluation
            
        except Exception as e:
            logger.error(f"Error evaluating quiz: {str(e)}")
            return {'error': str(e)}
    
    def _get_letter_grade(self, score: float) -> str:
        """Convert numeric score to letter grade."""
        if score >= 90:
            return 'A'
        elif score >= 80:
            return 'B'
        elif score >= 70:
            return 'C'
        elif score >= 60:
            return 'D'
        else:
            return 'F'
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        import datetime
        return datetime.datetime.now().isoformat()
    
    def get_quiz_statistics(self, quiz_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get statistics from multiple quiz results."""
        if not quiz_results:
            return {}
        
        scores = [result.get('score', 0) for result in quiz_results]
        
        stats = {
            'total_quizzes': len(quiz_results),
            'average_score': sum(scores) / len(scores),
            'highest_score': max(scores),
            'lowest_score': min(scores),
            'improvement_trend': self._calculate_trend(scores)
        }
        
        return stats
    
    def _calculate_trend(self, scores: List[float]) -> str:
        """Calculate if scores are improving, declining, or stable."""
        if len(scores) < 2:
            return 'insufficient_data'
        
        # Ensure we have enough scores for comparison
        if len(scores) < 6:
            return 'insufficient_data'
        
        recent_scores = scores[-3:]
        early_scores = scores[:3]
        
        recent_avg = sum(recent_scores) / len(recent_scores)
        early_avg = sum(early_scores) / len(early_scores)
        
        if recent_avg > early_avg + 5:
            return 'improving'
        elif recent_avg < early_avg - 5:
            return 'declining'
        else:
            return 'stable'