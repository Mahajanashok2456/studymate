"""Q&A engine module for generating answers using retrieved context."""

import logging
from typing import List, Dict, Any, Optional
import streamlit as st
import re
import random
from src.utils.config import Config
from src.vector_store import VectorStore

logger = logging.getLogger(__name__)

class QAEngine:
    """Handles question answering using retrieved context and language models."""
    
    def __init__(self, vector_store: VectorStore):
        """Initialize Q&A engine.
        
        Args:
            vector_store: Vector store instance for context retrieval
        """
        self.vector_store = vector_store
        self.qa_model_name = Config.get_model_config("qa_over_pdfs")
        self.chat_model_name = Config.get_model_config("chatbot")
        self.qa_pipeline = None
        self.chat_pipeline = None
        
        # Initialize models
        self._load_models()
    
    def _load_models(self):
        """Initialize simple rule-based Q&A system."""
        try:
            # Simple rule-based system - no models to load
            self.qa_pipeline = "simple_qa"  # Placeholder
            self.chat_pipeline = "simple_chat"  # Placeholder
            logger.info("Initialized simple rule-based Q&A system")
                
        except Exception as e:
            logger.error(f"Error initializing Q&A system: {str(e)}")
            st.error(f"Error initializing Q&A system: {str(e)}")
            raise
    
    def get_answer(self, question: str, max_context_length: int = None) -> str:
        """Get answer for a question using retrieved context.
        
        Args:
            question: User question
            max_context_length: Maximum context length to use
            
        Returns:
            Generated answer
        """
        try:
            max_length = max_context_length or Config.MAX_CONTEXT_LENGTH
            
            # Get relevant context
            context = self.vector_store.get_relevant_context(
                question, 
                max_chunks=3, 
                min_score=0.1
            )
            
            if not context or context == "No relevant context found.":
                return self._generate_fallback_response(question)
            
            # Truncate context if too long
            if len(context) > max_length:
                context = context[:max_length] + "..."
            
            # Use simple rule-based Q&A
            try:
                answer = self._simple_qa(question, context)
                
                if not answer:
                    return self._generate_fallback_response(question)
                
                # Format the answer with context
                formatted_answer = self._format_answer(answer, context, 0.8)
                return formatted_answer
                
            except Exception as e:
                logger.warning(f"Simple Q&A failed: {str(e)}")
                return self._generate_fallback_response(question)
            
        except Exception as e:
            logger.error(f"Error generating answer: {str(e)}")
            return f"I apologize, but I encountered an error while processing your question: {str(e)}"
    
    def _simple_qa(self, question: str, context: str) -> str:
        """Simple rule-based question answering.
        
        Args:
            question: User question
            context: Retrieved context
            
        Returns:
            Simple answer based on keyword matching
        """
        if not context:
            return ""
        
        # Extract keywords from question
        question_words = re.findall(r'\b\w+\b', question.lower())
        # Filter out common words
        stop_words = {'what', 'how', 'why', 'when', 'where', 'who', 'is', 'are', 'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        keywords = [word for word in question_words if word not in stop_words and len(word) > 2]
        
        if not keywords:
            return ""
        
        # Split context into sentences
        sentences = re.split(r'[.!?]+', context)
        
        # Score sentences based on keyword matches
        scored_sentences = []
        for sentence in sentences:
            if len(sentence.strip()) < 20:  # Skip very short sentences
                continue
            
            score = 0
            sentence_lower = sentence.lower()
            for keyword in keywords:
                if keyword in sentence_lower:
                    score += 1
            
            if score > 0:
                scored_sentences.append((sentence.strip(), score))
        
        if scored_sentences:
            # Sort by score and return the best matches
            scored_sentences.sort(key=lambda x: x[1], reverse=True)
            
            # Combine top 2-3 sentences for a more complete answer
            top_sentences = [s[0] for s in scored_sentences[:3]]
            answer = " ".join(top_sentences)
            
            # Limit response length
            if len(answer) > 500:
                answer = answer[:500] + "..."
            
            return answer
        
        return ""
    
    def _generate_chat_response(self, question: str, context: str) -> str:
        """Generate simple response based on context.
        
        Args:
            question: User question
            context: Retrieved context
            
        Returns:
            Simple response
        """
        try:
            # Use the same simple QA logic
            answer = self._simple_qa(question, context)
            
            if answer:
                return f"Based on the uploaded documents: {answer}"
            else:
                return self._generate_fallback_response(question)
            
        except Exception as e:
            logger.error(f"Error in chat response generation: {str(e)}")
            return self._generate_fallback_response(question)
    
    def _generate_fallback_response(self, question: str) -> str:
        """Generate fallback response when no context is found.
        
        Args:
            question: User question
            
        Returns:
            Fallback response
        """
        return f"""I couldn't find specific information in your uploaded documents to answer: "{question}"

This could be because:
1. The information isn't present in the uploaded documents
2. The question might need to be rephrased
3. The content might be in a format that's difficult to extract

Try:
- Rephrasing your question with different keywords
- Being more specific about what you're looking for
- Checking if the relevant content is clearly visible in your PDF"""
    
    def _format_answer(self, answer: str, context: str, confidence: float) -> str:
        """Format the answer with additional information.
        
        Args:
            answer: Generated answer
            context: Source context
            confidence: Confidence score
            
        Returns:
            Formatted answer
        """
        # Clean and format the answer
        answer = answer.strip()
        
        # Add confidence indicator
        confidence_text = ""
        if confidence > 0.8:
            confidence_text = "🟢 High confidence"
        elif confidence > 0.5:
            confidence_text = "🟡 Medium confidence"
        else:
            confidence_text = "🔴 Low confidence"
        
        formatted_answer = f"{answer}\n\n---\n*{confidence_text} (Score: {confidence:.2f})*"
        
        return formatted_answer
    
    def _clean_generated_answer(self, answer: str) -> str:
        """Clean up generated answer text.
        
        Args:
            answer: Raw generated answer
            
        Returns:
            Cleaned answer
        """
        # Remove common artifacts
        answer = answer.strip()
        
        # Remove repetitive patterns
        lines = answer.split('\n')
        cleaned_lines = []
        
        for line in lines:
            line = line.strip()
            if line and line not in cleaned_lines[-3:]:  # Avoid recent repetitions
                cleaned_lines.append(line)
        
        # Join and limit length
        cleaned_answer = '\n'.join(cleaned_lines)
        
        # Limit to reasonable length
        if len(cleaned_answer) > 1000:
            cleaned_answer = cleaned_answer[:1000] + "..."
        
        return cleaned_answer
    
    def get_multiple_answers(self, questions: List[str]) -> List[Dict[str, Any]]:
        """Get answers for multiple questions.
        
        Args:
            questions: List of questions
            
        Returns:
            List of answer dictionaries
        """
        results = []
        
        for i, question in enumerate(questions):
            try:
                with st.spinner(f"Processing question {i+1}/{len(questions)}..."):
                    answer = self.get_answer(question)
                    
                    results.append({
                        'question': question,
                        'answer': answer,
                        'question_id': i
                    })
                    
            except Exception as e:
                logger.error(f"Error processing question {i}: {str(e)}")
                results.append({
                    'question': question,
                    'answer': f"Error processing question: {str(e)}",
                    'question_id': i
                })
        
        return results
    
    def suggest_questions(self, context: str = None, num_questions: int = 5) -> List[str]:
        """Suggest relevant questions based on the document content.
        
        Args:
            context: Optional context to base suggestions on
            num_questions: Number of questions to suggest
            
        Returns:
            List of suggested questions
        """
        try:
            if not context and self.vector_store.chunks:
                # Use a sample of chunks for suggestions
                sample_chunks = self.vector_store.chunks[:3]
                context = " ".join([chunk['content'][:200] for chunk in sample_chunks])
            
            if not context:
                return [
                    "What are the main topics covered in this document?",
                    "Can you summarize the key points?",
                    "What are the most important concepts discussed?",
                    "Are there any specific examples mentioned?",
                    "What conclusions can be drawn from this content?"
                ]
            
            # Generate questions using chat model
            prompt = f"""Based on the following text, suggest {num_questions} relevant questions that a student might ask:

Text: {context[:500]}...

Questions:
1."""
            
            response = self.chat_pipeline(
                prompt,
                max_length=len(prompt) + 300,
                num_return_sequences=1,
                temperature=0.8
            )
            
            generated_text = response[0]['generated_text']
            questions_text = generated_text[len(prompt):]
            
            # Parse questions
            questions = self._parse_generated_questions("1." + questions_text, num_questions)
            
            return questions
            
        except Exception as e:
            logger.error(f"Error generating question suggestions: {str(e)}")
            return [
                "What are the main topics covered?",
                "Can you explain the key concepts?",
                "What examples are provided?",
                "How does this relate to the subject?",
                "What should I focus on studying?"
            ]
    
    def _parse_generated_questions(self, text: str, max_questions: int) -> List[str]:
        """Parse generated questions from text.
        
        Args:
            text: Generated text containing questions
            max_questions: Maximum number of questions to return
            
        Returns:
            List of parsed questions
        """
        questions = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            # Look for numbered questions
            if any(line.startswith(f"{i}.") for i in range(1, 20)):
                # Remove number and clean
                question = line.split('.', 1)[1].strip()
                if question and len(question) > 10:
                    questions.append(question)
                    
                    if len(questions) >= max_questions:
                        break
        
        return questions[:max_questions]
    
    def get_answer_with_sources(self, question: str) -> Dict[str, Any]:
        """Get answer with source information.
        
        Args:
            question: User question
            
        Returns:
            Dictionary containing answer and source information
        """
        try:
            # Get search results with scores
            search_results = self.vector_store.search(question, k=3)
            
            if not search_results:
                return {
                    'answer': self._generate_fallback_response(question),
                    'sources': [],
                    'confidence': 0.0
                }
            
            # Combine context
            context_parts = []
            sources = []
            
            for chunk, score in search_results:
                context_parts.append(chunk['content'])
                
                # Extract source information
                metadata = chunk.get('metadata', {})
                source_info = {
                    'file_name': metadata.get('file_name', 'Unknown'),
                    'chunk_id': chunk.get('chunk_id', 0),
                    'similarity_score': score,
                    'content_preview': chunk['content'][:200] + "..."
                }
                sources.append(source_info)
            
            context = "\n\n".join(context_parts)
            
            # Generate answer
            answer = self.get_answer(question)
            
            return {
                'answer': answer,
                'sources': sources,
                'context_used': context[:500] + "...",
                'num_sources': len(sources)
            }
            
        except Exception as e:
            logger.error(f"Error getting answer with sources: {str(e)}")
            return {
                'answer': f"Error processing question: {str(e)}",
                'sources': [],
                'confidence': 0.0
            }