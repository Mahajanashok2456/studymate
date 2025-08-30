import streamlit as st
import json
import re
from typing import List, Dict, Optional
from src.pdf_processor import PDFProcessor
from src.file_processor import UniversalFileProcessor
import random

class ChatbotEngine:
    """Simple rule-based chatbot for academic assistance"""
    
    def __init__(self):
        # Initialize simple response patterns
        self._init_response_patterns()
        st.success("✅ Simple chatbot engine loaded successfully!")
    
    def _init_response_patterns(self):
        """Initialize simple response patterns for rule-based chatbot."""
        self.response_patterns = {
            'greeting': [
                "Hello! I'm here to help you with your academic questions.",
                "Hi there! How can I assist you with your studies today?",
                "Welcome! I'm ready to help you understand your course materials."
            ],
            'question_starters': [
                "Based on the content you've uploaded, ",
                "From what I can see in your documents, ",
                "Looking at your materials, ",
                "According to the information provided, "
            ],
            'fallback_responses': [
                "I'd be happy to help! Could you please be more specific about what you'd like to know?",
                "That's an interesting question. Can you provide more context from your materials?",
                "I can help you with that. Let me look through the content you've shared.",
                "Great question! Based on your uploaded content, here's what I found:"
            ]
        }
        
        # Academic domains
        self.domains = [
            "Computer Science",
            "Data Science", 
            "Mechanical Engineering",
            "Electronics Engineering",
            "Civil Engineering",
            "Chemical Engineering",
            "Mathematics",
            "Physics",
            "Chemistry",
            "Biology",
            "Business Administration",
            "Economics",
            "Psychology",
            "Literature",
            "History",
            "General Studies"
        ]
        
        # System prompt template
        self.system_prompt = "You are a helpful AI assistant powered by IBM Granite. You provide accurate, helpful, and friendly responses to user questions with a focus on educational content and academic assistance."
    
    def extract_file_content(self, uploaded_files: List) -> str:
        """Extract text content from uploaded files of any supported format"""
        if not uploaded_files:
            return ""
        
        file_processor = UniversalFileProcessor()
        all_content = []
        
        for file in uploaded_files:
            try:
                # Process any file type using the universal file processor
                content = file_processor.extract_text_from_uploaded_file(file)
                if content:
                    file_info = file_processor.get_file_info(file)
                    file_type = file_info.get('extension', 'unknown')
                    all_content.append(f"=== Content from {file.name} ({file_type}) ===\n{content}\n")
            except Exception as e:
                st.error(f"Error processing {file.name}: {str(e)}")
        
        return "\n".join(all_content)
    
    def generate_response(self, user_question: str, file_content: str, domain: str, chat_history: List[Dict]) -> str:
        """Generate simple rule-based response based on user question and file content"""
        
        # Clean file content
        cleaned_content = self._clean_file_content(file_content)
        
        # Check for greeting patterns
        if self._is_greeting(user_question):
            return random.choice(self.response_patterns['greeting'])
        
        # Search for relevant content in the uploaded files
        relevant_content = self._find_relevant_content(user_question, cleaned_content)
        
        if relevant_content:
            # Generate response based on found content
            starter = random.choice(self.response_patterns['question_starters'])
            return f"{starter}{relevant_content}"
        else:
            # Fallback response
            return self._generate_domain_fallback(user_question, domain, file_content)
    
    def _is_greeting(self, text: str) -> bool:
        """Check if the input is a greeting."""
        greetings = ['hello', 'hi', 'hey', 'good morning', 'good afternoon', 'good evening']
        text_lower = text.lower()
        return any(greeting in text_lower for greeting in greetings)
    
    def _find_relevant_content(self, question: str, content: str) -> str:
        """Find relevant content based on question keywords."""
        if not content:
            return ""
        
        # Extract keywords from question
        question_words = re.findall(r'\b\w+\b', question.lower())
        # Filter out common words
        stop_words = {'what', 'how', 'why', 'when', 'where', 'who', 'is', 'are', 'the', 'a', 'an', 'and', 'or', 'but'}
        keywords = [word for word in question_words if word not in stop_words and len(word) > 2]
        
        if not keywords:
            return ""
        
        # Split content into sentences
        sentences = re.split(r'[.!?]+', content)
        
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
            # Sort by score and return the best match
            scored_sentences.sort(key=lambda x: x[1], reverse=True)
            best_sentence = scored_sentences[0][0]
            
            # Limit response length
            if len(best_sentence) > 300:
                best_sentence = best_sentence[:300] + "..."
            
            return best_sentence
        
        return ""
    
    def get_domains(self) -> List[str]:
        """Get list of available academic domains"""
        return self.domains
    
    def _get_domain_specific_greeting(self, domain: str) -> str:
        """Generate domain-specific greeting responses"""
        domain_greetings = {
            'Economics': "Hello! I'm here to help you with economics concepts, theories, and analysis. What would you like to learn about today?",
            'Mathematics': "Hi there! Ready to explore mathematical concepts and solve problems together? What can I help you with?",
            'Physics': "Hello! I'm your physics tutor. Whether it's mechanics, thermodynamics, or quantum physics, I'm here to help. What's your question?",
            'Chemistry': "Hi! Let's dive into the world of chemistry - from molecular structures to chemical reactions. How can I assist you?",
            'Biology': "Hello! I'm here to help you understand biological processes, from cellular biology to ecosystems. What would you like to explore?",
            'Computer Science': "Hi! Ready to code, debug, or learn about algorithms and data structures? I'm here to help with your computer science studies.",
            'History': "Hello! Let's explore historical events, analyze their significance, and understand their impact. What period or topic interests you?",
            'Literature': "Hi there! Whether it's analyzing texts, understanding literary devices, or exploring themes, I'm here to help with your literature studies.",
            'Psychology': "Hello! I'm here to help you understand human behavior, cognitive processes, and psychological theories. What would you like to learn?",
            'Philosophy': "Hi! Ready to explore philosophical questions, ethical dilemmas, and logical reasoning? How can I assist your philosophical journey?"
        }
        
        return domain_greetings.get(domain, f"Hello! I'm your AI tutor for {domain}. How can I help you with your studies today?")
    
    def _clean_file_content(self, file_content: str) -> str:
        """Clean file content for better processing"""
        if not file_content:
            return ""
        
        # Remove file metadata and formatting artifacts
        cleaned = file_content.replace('=== Content from', '').replace('===', '')
        cleaned = cleaned.replace('--- Page', '').replace('---', '')
        
        # Remove extra whitespace and normalize
        import re
        cleaned = re.sub(r'\s+', ' ', cleaned)
        cleaned = cleaned.strip()
        
        return cleaned
    
    def _clean_response(self, response: str, user_question: str, domain: str) -> str:
        """Clean and validate the generated response"""
        if not response:
            return ""
        
        # Remove common artifacts
        response = response.strip()
        
        # Remove prompt artifacts
        lines = response.split('\n')
        clean_lines = []
        
        for line in lines:
            line = line.strip()
            # Skip lines with prompt artifacts
            if (line.startswith(('Student:', 'Tutor:', 'Human:', 'Assistant:', 'System:')) or
                line.startswith('===') or
                len(line) == 0):
                continue
            clean_lines.append(line)
        
        cleaned_response = '\n'.join(clean_lines).strip()
        
        # Ensure minimum quality
        if len(cleaned_response) < 10 or not any(char.isalpha() for char in cleaned_response):
            return ""
        
        return cleaned_response
    
    def _generate_domain_fallback(self, user_question: str, domain: str, file_content: str) -> str:
        """Generate a domain-specific fallback response"""
        if file_content and file_content.strip():
            return f"Based on your uploaded {domain} material, I can help answer questions about the content. Could you please ask a more specific question about the topics covered in your file?"
        else:
            return f"I'm here to help with {domain} topics. Please upload relevant study materials or ask specific questions about {domain} concepts, and I'll do my best to assist you."
    
    def validate_setup(self) -> tuple[bool, str]:
        """Validate if the chatbot is properly set up"""
        if not hasattr(self, 'response_patterns') or not self.response_patterns:
            return False, "Response patterns not loaded properly."
        
        try:
            # Test rule-based response generation
            test_response = self.generate_response(
                "Hello", 
                "", 
                "general", 
                []
            )
            
            if test_response and len(test_response.strip()) > 0:
                return True, "Chatbot is ready!"
            else:
                return False, "Response generation test failed."
                
        except Exception as e:
            return False, f"Chatbot test failed: {str(e)}"