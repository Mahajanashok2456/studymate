"""Mock test generator for creating comprehensive practice tests."""

import logging
import json
import os
import random
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from src.utils.config import Config
from src.utils.helpers import clean_text, chunk_text, sanitize_filename
from src.quiz_generator import QuizGenerator

logger = logging.getLogger(__name__)

class MockTestGenerator:
    """Generates comprehensive mock tests from study materials."""
    
    def __init__(self):
        """Initialize mock test generator."""
        self.quiz_generator = QuizGenerator()
        self.tests_dir = os.path.join(Config.DATA_DIR, "mock_tests")
        self.results_dir = os.path.join(Config.DATA_DIR, "test_results")
        
        os.makedirs(self.tests_dir, exist_ok=True)
        os.makedirs(self.results_dir, exist_ok=True)
        
        # Test configuration
        self.difficulty_levels = ['easy', 'medium', 'hard']
        self.question_types = ['multiple_choice', 'true_false', 'fill_blank', 'short_answer']
        
        # Default test parameters
        self.default_test_config = {
            'duration_minutes': 60,
            'total_questions': 25,
            'question_distribution': {
                'multiple_choice': 0.6,
                'true_false': 0.2,
                'fill_blank': 0.15,
                'short_answer': 0.05
            },
            'difficulty_distribution': {
                'easy': 0.3,
                'medium': 0.5,
                'hard': 0.2
            },
            'passing_score': 70
        }
    
    def create_mock_test(self, content: str, test_config: Optional[Dict[str, Any]] = None,
                        test_name: str = None, subject: str = None) -> Dict[str, Any]:
        """Create a comprehensive mock test from content.
        
        Args:
            content: Study material content
            test_config: Test configuration parameters
            test_name: Name for the test
            subject: Subject/topic of the test
            
        Returns:
            Dictionary containing the generated test
        """
        try:
            if test_config is None:
                test_config = self.default_test_config.copy()
            
            if test_name is None:
                test_name = f"Mock Test {datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            logger.info(f"Creating mock test: {test_name}")
            
            # Clean and prepare content
            cleaned_content = clean_text(content)
            
            if len(cleaned_content) < 200:
                raise ValueError("Content too short to generate a comprehensive test")
            
            # Generate questions based on configuration
            questions = self._generate_test_questions(
                cleaned_content, 
                test_config['total_questions'],
                test_config['question_distribution'],
                test_config['difficulty_distribution']
            )
            
            # Create test metadata
            test_id = f"test_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{random.randint(1000, 9999)}"
            
            mock_test = {
                'test_id': test_id,
                'test_name': test_name,
                'subject': subject or 'General',
                'created_at': datetime.now().isoformat(),
                'duration_minutes': test_config['duration_minutes'],
                'total_questions': len(questions),
                'passing_score': test_config['passing_score'],
                'instructions': self._generate_test_instructions(test_config),
                'questions': questions,
                'question_types_count': self._count_question_types(questions),
                'difficulty_distribution': self._count_difficulty_levels(questions),
                'estimated_time_per_question': test_config['duration_minutes'] / len(questions) if questions else 0
            }
            
            # Save test
            self._save_test(mock_test)
            
            logger.info(f"Mock test created successfully with {len(questions)} questions")
            return mock_test
        
        except Exception as e:
            logger.error(f"Error creating mock test: {str(e)}")
            raise
    
    def _generate_test_questions(self, content: str, total_questions: int,
                               question_distribution: Dict[str, float],
                               difficulty_distribution: Dict[str, float]) -> List[Dict[str, Any]]:
        """Generate questions for the test based on distribution."""
        questions = []
        
        # Calculate number of questions per type
        question_counts = {}
        for q_type, ratio in question_distribution.items():
            question_counts[q_type] = max(1, int(total_questions * ratio))
        
        # Adjust to match total
        current_total = sum(question_counts.values())
        if current_total != total_questions:
            # Adjust the largest category
            largest_type = max(question_counts.keys(), key=lambda k: question_counts[k])
            question_counts[largest_type] += (total_questions - current_total)
        
        # Split content into chunks for question generation
        content_chunks = chunk_text(content, chunk_size=500, overlap=50)
        
        # Generate questions for each type
        for question_type, count in question_counts.items():
            if count <= 0:
                continue
            
            type_questions = self._generate_questions_by_type(
                content_chunks, question_type, count, difficulty_distribution
            )
            questions.extend(type_questions)
        
        # Shuffle questions
        random.shuffle(questions)
        
        # Add question numbers
        for i, question in enumerate(questions, 1):
            question['question_number'] = i
        
        return questions[:total_questions]
    
    def _generate_questions_by_type(self, content_chunks: List[str], question_type: str,
                                  count: int, difficulty_distribution: Dict[str, float]) -> List[Dict[str, Any]]:
        """Generate questions of a specific type."""
        questions = []
        
        # Calculate difficulty distribution for this type
        difficulty_counts = {}
        for difficulty, ratio in difficulty_distribution.items():
            difficulty_counts[difficulty] = max(1, int(count * ratio))
        
        # Adjust to match count
        current_total = sum(difficulty_counts.values())
        if current_total != count:
            largest_difficulty = max(difficulty_counts.keys(), key=lambda k: difficulty_counts[k])
            difficulty_counts[largest_difficulty] += (count - current_total)
        
        # Generate questions for each difficulty level
        for difficulty, diff_count in difficulty_counts.items():
            if diff_count <= 0:
                continue
            
            # Select random chunks for this difficulty
            selected_chunks = random.sample(
                content_chunks, 
                min(diff_count, len(content_chunks))
            )
            
            for i, chunk in enumerate(selected_chunks[:diff_count]):
                try:
                    if question_type == 'multiple_choice':
                        question = self._generate_multiple_choice(chunk, difficulty)
                    elif question_type == 'true_false':
                        question = self._generate_true_false(chunk, difficulty)
                    elif question_type == 'fill_blank':
                        question = self._generate_fill_blank(chunk, difficulty)
                    elif question_type == 'short_answer':
                        question = self._generate_short_answer(chunk, difficulty)
                    else:
                        continue
                    
                    if question:
                        questions.append(question)
                
                except Exception as e:
                    logger.warning(f"Error generating {question_type} question: {str(e)}")
                    continue
        
        return questions
    
    def _generate_multiple_choice(self, content: str, difficulty: str) -> Optional[Dict[str, Any]]:
        """Generate a multiple choice question."""
        try:
            # Use quiz generator for multiple choice
            quiz_result = self.quiz_generator.generate_quiz(
                content, num_questions=1, question_type='multiple_choice'
            )
            
            if quiz_result['questions']:
                question = quiz_result['questions'][0]
                
                return {
                    'type': 'multiple_choice',
                    'difficulty': difficulty,
                    'question': question['question'],
                    'options': question['options'],
                    'correct_answer': question['correct_answer'],
                    'explanation': question.get('explanation', ''),
                    'points': self._get_points_by_difficulty(difficulty),
                    'estimated_time_seconds': self._get_time_by_difficulty(difficulty, 'multiple_choice')
                }
        
        except Exception as e:
            logger.warning(f"Error generating multiple choice question: {str(e)}")
            return None
    
    def _generate_true_false(self, content: str, difficulty: str) -> Optional[Dict[str, Any]]:
        """Generate a true/false question."""
        try:
            quiz_result = self.quiz_generator.generate_quiz(
                content, num_questions=1, question_type='true_false'
            )
            
            if quiz_result['questions']:
                question = quiz_result['questions'][0]
                
                return {
                    'type': 'true_false',
                    'difficulty': difficulty,
                    'question': question['question'],
                    'correct_answer': question['correct_answer'],
                    'explanation': question.get('explanation', ''),
                    'points': self._get_points_by_difficulty(difficulty),
                    'estimated_time_seconds': self._get_time_by_difficulty(difficulty, 'true_false')
                }
        
        except Exception as e:
            logger.warning(f"Error generating true/false question: {str(e)}")
            return None
    
    def _generate_fill_blank(self, content: str, difficulty: str) -> Optional[Dict[str, Any]]:
        """Generate a fill-in-the-blank question."""
        try:
            quiz_result = self.quiz_generator.generate_quiz(
                content, num_questions=1, question_type='fill_blank'
            )
            
            if quiz_result['questions']:
                question = quiz_result['questions'][0]
                
                return {
                    'type': 'fill_blank',
                    'difficulty': difficulty,
                    'question': question['question'],
                    'correct_answer': question['correct_answer'],
                    'acceptable_answers': question.get('acceptable_answers', [question['correct_answer']]),
                    'explanation': question.get('explanation', ''),
                    'points': self._get_points_by_difficulty(difficulty),
                    'estimated_time_seconds': self._get_time_by_difficulty(difficulty, 'fill_blank')
                }
        
        except Exception as e:
            logger.warning(f"Error generating fill blank question: {str(e)}")
            return None
    
    def _generate_short_answer(self, content: str, difficulty: str) -> Optional[Dict[str, Any]]:
        """Generate a short answer question."""
        try:
            # Extract key concepts for short answer questions
            sentences = content.split('. ')
            if not sentences:
                return None
            
            # Select a sentence with good information content
            selected_sentence = random.choice([s for s in sentences if len(s.split()) > 8])
            
            # Create question by removing key information
            words = selected_sentence.split()
            if len(words) < 10:
                return None
            
            # Generate question based on difficulty
            if difficulty == 'easy':
                question_prompt = f"Based on the following context, answer briefly: {selected_sentence[:100]}..."
                question = "What is the main concept described?"
            elif difficulty == 'medium':
                question = f"Explain the significance of: {' '.join(words[:8])}..."
            else:  # hard
                question = f"Analyze and discuss: {selected_sentence}"
            
            # Generate sample answer
            sample_answer = selected_sentence if len(selected_sentence) < 200 else selected_sentence[:200] + "..."
            
            return {
                'type': 'short_answer',
                'difficulty': difficulty,
                'question': question,
                'sample_answer': sample_answer,
                'grading_criteria': self._generate_grading_criteria(difficulty),
                'points': self._get_points_by_difficulty(difficulty),
                'estimated_time_seconds': self._get_time_by_difficulty(difficulty, 'short_answer')
            }
        
        except Exception as e:
            logger.warning(f"Error generating short answer question: {str(e)}")
            return None
    
    def _get_points_by_difficulty(self, difficulty: str) -> int:
        """Get points based on difficulty level."""
        points_map = {
            'easy': 1,
            'medium': 2,
            'hard': 3
        }
        return points_map.get(difficulty, 1)
    
    def _get_time_by_difficulty(self, difficulty: str, question_type: str) -> int:
        """Get estimated time in seconds based on difficulty and type."""
        base_times = {
            'multiple_choice': {'easy': 60, 'medium': 90, 'hard': 120},
            'true_false': {'easy': 30, 'medium': 45, 'hard': 60},
            'fill_blank': {'easy': 45, 'medium': 75, 'hard': 105},
            'short_answer': {'easy': 180, 'medium': 300, 'hard': 420}
        }
        
        return base_times.get(question_type, {}).get(difficulty, 60)
    
    def _generate_grading_criteria(self, difficulty: str) -> List[str]:
        """Generate grading criteria for short answer questions."""
        if difficulty == 'easy':
            return [
                "Identifies main concept correctly",
                "Uses appropriate terminology",
                "Answer is clear and concise"
            ]
        elif difficulty == 'medium':
            return [
                "Demonstrates understanding of concept",
                "Provides relevant examples or details",
                "Uses proper terminology and grammar",
                "Shows logical reasoning"
            ]
        else:  # hard
            return [
                "Shows deep understanding of topic",
                "Provides comprehensive analysis",
                "Uses advanced terminology correctly",
                "Demonstrates critical thinking",
                "Connects concepts effectively"
            ]
    
    def _generate_test_instructions(self, test_config: Dict[str, Any]) -> str:
        """Generate test instructions."""
        instructions = f"""
MOCK TEST INSTRUCTIONS

1. Time Limit: {test_config['duration_minutes']} minutes
2. Total Questions: {test_config['total_questions']}
3. Passing Score: {test_config['passing_score']}%

GENERAL GUIDELINES:
• Read each question carefully before answering
• For multiple choice questions, select the best answer
• For true/false questions, mark T for true or F for false
• For fill-in-the-blank questions, provide the missing word(s)
• For short answer questions, write clear and concise responses
• Manage your time effectively
• Review your answers if time permits

GOOD LUCK!
"""
        return instructions.strip()
    
    def _count_question_types(self, questions: List[Dict[str, Any]]) -> Dict[str, int]:
        """Count questions by type."""
        counts = {}
        for question in questions:
            q_type = question.get('type', 'unknown')
            counts[q_type] = counts.get(q_type, 0) + 1
        return counts
    
    def _count_difficulty_levels(self, questions: List[Dict[str, Any]]) -> Dict[str, int]:
        """Count questions by difficulty."""
        counts = {}
        for question in questions:
            difficulty = question.get('difficulty', 'unknown')
            counts[difficulty] = counts.get(difficulty, 0) + 1
        return counts
    
    def _save_test(self, test: Dict[str, Any]):
        """Save test to file."""
        try:
            filename = f"{sanitize_filename(test['test_name'])}_{test['test_id']}.json"
            filepath = os.path.join(self.tests_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(test, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Test saved: {filepath}")
        
        except Exception as e:
            logger.error(f"Error saving test: {str(e)}")
    
    def load_test(self, test_id: str) -> Optional[Dict[str, Any]]:
        """Load a test by ID."""
        try:
            for filename in os.listdir(self.tests_dir):
                if test_id in filename and filename.endswith('.json'):
                    filepath = os.path.join(self.tests_dir, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        return json.load(f)
            
            logger.warning(f"Test not found: {test_id}")
            return None
        
        except Exception as e:
            logger.error(f"Error loading test: {str(e)}")
            return None
    
    def get_available_tests(self) -> List[Dict[str, Any]]:
        """Get list of available tests."""
        tests = []
        
        try:
            for filename in os.listdir(self.tests_dir):
                if filename.endswith('.json'):
                    filepath = os.path.join(self.tests_dir, filename)
                    try:
                        with open(filepath, 'r', encoding='utf-8') as f:
                            test_data = json.load(f)
                            
                        test_info = {
                            'test_id': test_data.get('test_id'),
                            'test_name': test_data.get('test_name'),
                            'subject': test_data.get('subject'),
                            'created_at': test_data.get('created_at'),
                            'total_questions': test_data.get('total_questions'),
                            'duration_minutes': test_data.get('duration_minutes'),
                            'passing_score': test_data.get('passing_score')
                        }
                        tests.append(test_info)
                    
                    except Exception as e:
                        logger.warning(f"Error reading test file {filename}: {str(e)}")
                        continue
        
        except Exception as e:
            logger.error(f"Error getting available tests: {str(e)}")
        
        # Sort by creation date (newest first)
        tests.sort(key=lambda x: x.get('created_at', ''), reverse=True)
        return tests
    
    def evaluate_test_submission(self, test_id: str, answers: Dict[str, Any],
                               time_taken_minutes: float) -> Dict[str, Any]:
        """Evaluate a test submission.
        
        Args:
            test_id: ID of the test
            answers: Dictionary of question_number -> answer
            time_taken_minutes: Time taken to complete the test
            
        Returns:
            Dictionary containing evaluation results
        """
        try:
            test = self.load_test(test_id)
            if not test:
                raise ValueError(f"Test not found: {test_id}")
            
            results = {
                'test_id': test_id,
                'test_name': test['test_name'],
                'submitted_at': datetime.now().isoformat(),
                'time_taken_minutes': time_taken_minutes,
                'total_questions': len(test['questions']),
                'answers_submitted': len(answers),
                'question_results': [],
                'score_breakdown': {},
                'total_score': 0,
                'max_possible_score': 0,
                'percentage': 0,
                'passed': False,
                'time_efficiency': 0
            }
            
            total_points_earned = 0
            total_points_possible = 0
            correct_answers = 0
            
            # Evaluate each question
            for question in test['questions']:
                question_num = question['question_number']
                user_answer = answers.get(str(question_num), '')
                
                question_result = self._evaluate_question(question, user_answer)
                results['question_results'].append(question_result)
                
                total_points_earned += question_result['points_earned']
                total_points_possible += question_result['points_possible']
                
                if question_result['is_correct']:
                    correct_answers += 1
            
            # Calculate overall results
            results['total_score'] = total_points_earned
            results['max_possible_score'] = total_points_possible
            results['percentage'] = (total_points_earned / total_points_possible * 100) if total_points_possible > 0 else 0
            results['passed'] = results['percentage'] >= test['passing_score']
            results['correct_answers'] = correct_answers
            results['accuracy'] = (correct_answers / len(test['questions']) * 100) if test['questions'] else 0
            
            # Time efficiency (percentage of allocated time used)
            results['time_efficiency'] = (time_taken_minutes / test['duration_minutes'] * 100) if test['duration_minutes'] > 0 else 0
            
            # Score breakdown by question type and difficulty
            results['score_breakdown'] = self._calculate_score_breakdown(results['question_results'])
            
            # Save results
            self._save_test_results(results)
            
            return results
        
        except Exception as e:
            logger.error(f"Error evaluating test submission: {str(e)}")
            raise
    
    def _evaluate_question(self, question: Dict[str, Any], user_answer: str) -> Dict[str, Any]:
        """Evaluate a single question."""
        question_type = question['type']
        points_possible = question.get('points', 1)
        
        result = {
            'question_number': question['question_number'],
            'question_type': question_type,
            'difficulty': question.get('difficulty', 'medium'),
            'user_answer': user_answer,
            'correct_answer': question.get('correct_answer', ''),
            'points_possible': points_possible,
            'points_earned': 0,
            'is_correct': False,
            'feedback': ''
        }
        
        if not user_answer.strip():
            result['feedback'] = 'No answer provided'
            return result
        
        try:
            if question_type == 'multiple_choice':
                is_correct = user_answer.strip().upper() == question['correct_answer'].strip().upper()
                result['is_correct'] = is_correct
                result['points_earned'] = points_possible if is_correct else 0
                result['feedback'] = 'Correct!' if is_correct else f"Incorrect. The correct answer is {question['correct_answer']}"
            
            elif question_type == 'true_false':
                user_bool = user_answer.strip().upper() in ['T', 'TRUE', '1', 'YES']
                correct_bool = question['correct_answer'] in [True, 'T', 'True', 'true', '1', 'YES', 'yes']
                is_correct = user_bool == correct_bool
                result['is_correct'] = is_correct
                result['points_earned'] = points_possible if is_correct else 0
                result['feedback'] = 'Correct!' if is_correct else f"Incorrect. The correct answer is {question['correct_answer']}"
            
            elif question_type == 'fill_blank':
                acceptable_answers = question.get('acceptable_answers', [question['correct_answer']])
                is_correct = any(
                    user_answer.strip().lower() == ans.strip().lower() 
                    for ans in acceptable_answers
                )
                result['is_correct'] = is_correct
                result['points_earned'] = points_possible if is_correct else 0
                result['feedback'] = 'Correct!' if is_correct else f"Incorrect. Acceptable answers: {', '.join(acceptable_answers)}"
            
            elif question_type == 'short_answer':
                # For short answers, give partial credit based on keyword matching
                sample_answer = question.get('sample_answer', '')
                score = self._score_short_answer(user_answer, sample_answer)
                result['points_earned'] = int(points_possible * score)
                result['is_correct'] = score >= 0.7  # 70% threshold for "correct"
                result['feedback'] = f"Score: {score*100:.1f}%. {self._generate_short_answer_feedback(score)}"
            
            # Add explanation if available
            if 'explanation' in question and question['explanation']:
                result['explanation'] = question['explanation']
        
        except Exception as e:
            logger.error(f"Error evaluating question {question.get('question_number', 'unknown')}: {str(e)}")
            result['feedback'] = 'Error in evaluation'
        
        return result
    
    def _score_short_answer(self, user_answer: str, sample_answer: str) -> float:
        """Score a short answer question (0.0 to 1.0)."""
        try:
            if not user_answer.strip():
                return 0.0
            
            user_words = set(user_answer.lower().split())
            sample_words = set(sample_answer.lower().split())
            
            if not sample_words:
                return 0.5  # Default score if no sample answer
            
            # Calculate word overlap
            overlap = len(user_words.intersection(sample_words))
            union = len(user_words.union(sample_words))
            
            if union == 0:
                return 0.0
            
            # Jaccard similarity with length bonus
            jaccard = overlap / union
            
            # Length bonus (prefer answers of appropriate length)
            length_ratio = min(len(user_answer), len(sample_answer)) / max(len(user_answer), len(sample_answer))
            length_bonus = length_ratio * 0.2
            
            return min(1.0, jaccard + length_bonus)
        
        except Exception as e:
            logger.error(f"Error scoring short answer: {str(e)}")
            return 0.5
    
    def _generate_short_answer_feedback(self, score: float) -> str:
        """Generate feedback for short answer questions."""
        if score >= 0.9:
            return "Excellent answer!"
        elif score >= 0.7:
            return "Good answer with key points covered."
        elif score >= 0.5:
            return "Partial credit. Consider adding more detail."
        elif score >= 0.3:
            return "Some relevant points mentioned. Needs improvement."
        else:
            return "Answer needs significant improvement."
    
    def _calculate_score_breakdown(self, question_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate score breakdown by type and difficulty."""
        breakdown = {
            'by_type': {},
            'by_difficulty': {}
        }
        
        # Group by type
        type_groups = {}
        for result in question_results:
            q_type = result['question_type']
            if q_type not in type_groups:
                type_groups[q_type] = []
            type_groups[q_type].append(result)
        
        for q_type, results in type_groups.items():
            total_earned = sum(r['points_earned'] for r in results)
            total_possible = sum(r['points_possible'] for r in results)
            percentage = (total_earned / total_possible * 100) if total_possible > 0 else 0
            
            breakdown['by_type'][q_type] = {
                'points_earned': total_earned,
                'points_possible': total_possible,
                'percentage': percentage,
                'count': len(results)
            }
        
        # Group by difficulty
        difficulty_groups = {}
        for result in question_results:
            difficulty = result['difficulty']
            if difficulty not in difficulty_groups:
                difficulty_groups[difficulty] = []
            difficulty_groups[difficulty].append(result)
        
        for difficulty, results in difficulty_groups.items():
            total_earned = sum(r['points_earned'] for r in results)
            total_possible = sum(r['points_possible'] for r in results)
            percentage = (total_earned / total_possible * 100) if total_possible > 0 else 0
            
            breakdown['by_difficulty'][difficulty] = {
                'points_earned': total_earned,
                'points_possible': total_possible,
                'percentage': percentage,
                'count': len(results)
            }
        
        return breakdown
    
    def _save_test_results(self, results: Dict[str, Any]):
        """Save test results to file."""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"result_{results['test_id']}_{timestamp}.json"
            filepath = os.path.join(self.results_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Test results saved: {filepath}")
        
        except Exception as e:
            logger.error(f"Error saving test results: {str(e)}")
    
    def get_test_statistics(self, test_id: str) -> Dict[str, Any]:
        """Get statistics for a specific test."""
        try:
            # Find all result files for this test
            result_files = []
            for filename in os.listdir(self.results_dir):
                if test_id in filename and filename.endswith('.json'):
                    result_files.append(filename)
            
            if not result_files:
                return {'error': 'No results found for this test'}
            
            # Load all results
            all_results = []
            for filename in result_files:
                filepath = os.path.join(self.results_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        result = json.load(f)
                        all_results.append(result)
                except Exception as e:
                    logger.warning(f"Error reading result file {filename}: {str(e)}")
            
            if not all_results:
                return {'error': 'No valid results found'}
            
            # Calculate statistics
            scores = [r['percentage'] for r in all_results]
            times = [r['time_taken_minutes'] for r in all_results]
            
            stats = {
                'test_id': test_id,
                'total_attempts': len(all_results),
                'average_score': sum(scores) / len(scores),
                'highest_score': max(scores),
                'lowest_score': min(scores),
                'pass_rate': len([s for s in scores if s >= all_results[0].get('passed', 70)]) / len(scores) * 100,
                'average_time_minutes': sum(times) / len(times),
                'fastest_time_minutes': min(times),
                'slowest_time_minutes': max(times)
            }
            
            return stats
        
        except Exception as e:
            logger.error(f"Error getting test statistics: {str(e)}")
            return {'error': str(e)}