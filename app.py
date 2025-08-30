import streamlit as st
import os
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from src.pdf_processor import PDFProcessor
from src.file_processor import UniversalFileProcessor
from src.mock_test_generator import MockTestGenerator
from src.quiz_generator import QuizGenerator
from src.flashcard_generator import FlashcardGenerator
from src.notes_manager import NotesManager
from src.ai_summarizer import AISummarizer
from src.progress_tracker import ProgressTracker
from src.image_generator import ImageGenerator
from src.chatbot_engine import ChatbotEngine


def main():
    st.set_page_config(
        page_title="StudyMate - AI Study Assistant",
        page_icon="📚",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize session state
    if 'uploaded_files' not in st.session_state:
        st.session_state.uploaded_files = []
    
    # Initialize file processor
    if 'file_processor' not in st.session_state:
        st.session_state.file_processor = UniversalFileProcessor()
    
    # Sidebar for file upload and navigation
    with st.sidebar:
        st.title("📚 StudyMate")
        st.markdown("---")
        
        # File upload
        st.subheader("📁 Upload Documents")
        uploaded_files = st.file_uploader(
            "Choose any files",
            accept_multiple_files=True,
            key="file_uploader",
            help="Upload any file format - PDFs, Word docs, images, spreadsheets, presentations, code files, and more!"
        )
        
        if uploaded_files:
            st.session_state.uploaded_files = uploaded_files
            st.success(f"✅ {len(uploaded_files)} file(s) uploaded")
        
        st.markdown("---")
        
        # Navigation
        st.subheader("🧭 Navigation")
        feature = st.selectbox(
            "Choose a feature:",
            ["Progress Tracker", "Notes Manager", "AI Summarizer", "AI Chatbot", "Flashcards", "Quiz Generator", "Mock Tests", "Image Generator"]
        )
    
    # Main content area
    if feature == "Progress Tracker":
        show_progress_interface()
    elif feature == "Notes Manager":
        show_notes_interface()
    elif feature == "AI Summarizer":
        show_summarizer_interface()
    elif feature == "AI Chatbot":
        show_chatbot_interface()
    elif feature == "Flashcards":
        show_flashcards_interface()
    elif feature == "Quiz Generator":
        show_quiz_interface()
    elif feature == "Mock Tests":
        show_mock_tests_interface()
    elif feature == "Image Generator":
        show_image_generator_interface()

def show_progress_interface():
    """Progress tracking interface"""
    st.title("📊 Progress Tracker")
    st.markdown("Track your learning progress and achievements.")
    
    # Initialize progress tracker
    if 'progress_tracker' not in st.session_state:
        st.session_state.progress_tracker = ProgressTracker()
    
    # Create tabs for different progress views
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Overview", "🏷️ Tags", "📅 Recent Sessions", "🎯 Goals"])
    
    with tab1:
        st.markdown("### Overall Statistics")
        
        # Get learning insights which contains overall stats
        insights = st.session_state.progress_tracker.get_learning_insights()
        
        # Display metrics in columns
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Sessions", insights.get('total_sessions', 0))
        with col2:
            st.metric("Study Time (hrs)", f"{insights.get('total_study_time', 0)/60:.1f}")
        with col3:
            st.metric("Learning Streak", f"{insights.get('learning_streak', 0)} days")
        with col4:
            st.metric("Avg Session (min)", f"{insights.get('avg_session_duration', 0):.1f}")
        
        # Show quiz performance if available
        quiz_perf = insights.get('quiz_performance', {})
        if quiz_perf:
            st.markdown("### Quiz Performance")
            col5, col6 = st.columns(2)
            with col5:
                st.metric("Avg Quiz Score", f"{quiz_perf.get('avg_score', 0):.1f}%")
            with col6:
                st.metric("Total Quizzes", quiz_perf.get('total_quizzes', 0))
        
        # Show recommendations
        recommendations = insights.get('recommendations', [])
        if recommendations:
            st.markdown("### Recommendations")
            for rec in recommendations:
                st.info(rec)
    
    with tab2:
        st.markdown("### Activity Types")
        insights = st.session_state.progress_tracker.get_learning_insights()
        preferred_activities = insights.get('preferred_activities', [])
        if preferred_activities:
            for activity in preferred_activities:
                st.write(f"**{activity.get('type', 'Unknown')}**: {activity.get('count', 0)} sessions")
        else:
            st.info("No activities recorded yet.")
    
    with tab3:
        st.markdown("### Recent Sessions")
        recent_sessions = st.session_state.progress_tracker.get_recent_sessions()
        if recent_sessions:
            for session in recent_sessions:
                session_date = session.get('start_time', 'Unknown')
                if session_date != 'Unknown':
                    try:
                        from datetime import datetime
                        dt = datetime.fromisoformat(session_date)
                        session_date = dt.strftime('%Y-%m-%d %H:%M')
                    except:
                        pass
                
                with st.expander(f"Session on {session_date}"): 
                    st.write(f"Activity: {session.get('activity_type', 'Unknown')}")
                    st.write(f"Duration: {session.get('duration_minutes', 0):.1f} minutes")
                    if session.get('document_name'):
                        st.write(f"Document: {session.get('document_name')}")
                    st.write(f"Questions Asked: {session.get('questions_asked', 0)}")
        else:
            st.info("No recent sessions found.")
    
    with tab4:
        st.markdown("### Learning Goals")
        
        # Show existing goals
        goals = st.session_state.progress_tracker.get_goals(active_only=True)
        if goals:
            st.markdown("#### Current Goals")
            for goal in goals:
                progress_pct = (goal.get('progress', 0) / goal.get('target_value', 1)) * 100
                st.progress(min(progress_pct / 100, 1.0))
                st.write(f"**{goal.get('description', 'Goal')}**: {goal.get('progress', 0):.1f} / {goal.get('target_value', 0)} ({progress_pct:.1f}%)")
        else:
            st.info("No goals set yet.")
        
        # Add new goal
        st.markdown("#### Set New Goal")
        with st.form("new_goal"):
            goal_type = st.selectbox("Goal Type", ["study_time", "sessions", "quiz_score", "questions_asked"])
            target_value = st.number_input("Target Value", min_value=1, value=10)
            description = st.text_input("Description (optional)")
            
            if st.form_submit_button("Set Goal"):
                try:
                    goal_id = st.session_state.progress_tracker.set_learning_goal(
                        goal_type=goal_type,
                        target_value=target_value,
                        description=description
                    )
                    st.success(f"Goal set successfully! ID: {goal_id}")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error setting goal: {str(e)}")

def show_summarizer_interface():
    """AI summarizer interface"""
    st.title("🤖 AI Summarizer")
    st.markdown("Generate intelligent summaries and analysis of your documents.")
    
    if not st.session_state.uploaded_files:
        st.warning("⚠️ Please upload PDF documents first using the sidebar.")
        return
    
    # Initialize AI summarizer
    if 'ai_summarizer' not in st.session_state:
        st.session_state.ai_summarizer = AISummarizer()
    
    # Create tabs
    tab1, tab2, tab3 = st.tabs(["⚡ Quick Summary", "🔍 Detailed Analysis", "💾 Saved Summaries"])
    
    with tab1:
        st.markdown("### Quick Summary")
        
        # Document selection
        file_names = [f.name for f in st.session_state.uploaded_files]
        selected_file = st.selectbox("Select document:", file_names)
        
        # Summary options in columns
        col1, col2, col3 = st.columns(3)
        
        with col1:
            complexity_level = st.selectbox(
                "Summary Level:",
                ["basic", "medium", "advanced"],
                index=1,
                help="Basic: Simple bullet points\nMedium: Balanced summary\nAdvanced: Detailed analysis"
            )
        
        with col2:
            language = st.selectbox(
                "Language:",
                [("en", "English"), ("es", "Spanish"), ("fr", "French"), ("de", "German"), ("it", "Italian"), ("hi", "Hindi"), ("te", "Telugu")],
                format_func=lambda x: x[1]
            )
            language_code = language[0]
        
        with col3:
            st.write("")
            st.write("")
            speak_enabled = st.checkbox("🔊 Enable Text-to-Speech", value=False)
        
        if selected_file and st.button("Generate Summary", type="primary"):
            with st.spinner("Generating summary..."):
                # Find the selected file
                selected_file_obj = next(f for f in st.session_state.uploaded_files if f.name == selected_file)
                
                # Process and summarize with complexity and language options
                summary_result = st.session_state.ai_summarizer.generate_summary_with_complexity(
                    selected_file_obj, 
                    complexity_level=complexity_level,
                    language=language_code
                )
                
                st.markdown("### Summary")
                
                # Display summary with metadata
                if 'error' in summary_result:
                    st.error(f"Error: {summary_result['error']}")
                else:
                    # Summary text
                    summary_text = summary_result.get('summary', 'No summary generated')
                    st.write(summary_text)
                    
                    # Summary metadata
                    with st.expander("📊 Summary Details"):
                        col_meta1, col_meta2, col_meta3 = st.columns(3)
                        with col_meta1:
                            st.metric("Complexity Level", complexity_level.title())
                        with col_meta2:
                            st.metric("Language", language[1])
                        with col_meta3:
                            compression_ratio = summary_result.get('compression_ratio', 0)
                            st.metric("Compression", f"{compression_ratio:.1%}")
                    
                    # Text-to-speech functionality
                    if speak_enabled:
                        st.markdown("### 🔊 Text-to-Speech")
                        
                        # Voice settings (define before use)
                        voice_speed = st.slider("Speech Speed", 0.5, 2.0, 1.0, 0.1)
                        
                        # Create audio controls
                        col_audio1, col_audio2 = st.columns([1, 3])
                        
                        with col_audio1:
                            if st.button("🎵 Speak Summary", key="speak_btn"):
                                with st.spinner("Generating speech..."):
                                    try:
                                        # Initialize TTS engine and generate speech
                                        # Initialize TTS engine if not already done
                                        if 'tts_engine' not in st.session_state:
                                            from src.tts_engine import TTSEngine
                                            st.session_state.tts_engine = TTSEngine()
                                        
                                        # Generate speech
                                        tts_result = st.session_state.tts_engine.synthesize_speech(
                                            summary_text, 
                                            language=language_code, 
                                            speed=voice_speed
                                        )
                                        
                                        if tts_result:
                                            if tts_result.get('use_browser_tts', False):
                                                # Use browser-based TTS as fallback
                                                browser_tts_html = f"""
                                                <script>
                                                    function speakText() {{
                                                        if ('speechSynthesis' in window) {{
                                                            const utterance = new SpeechSynthesisUtterance(`{tts_result['text'].replace('`', '\\`')}`);
                                                            utterance.lang = '{tts_result['language']}';
                                                            utterance.rate = {tts_result['speed']};
                                                            speechSynthesis.speak(utterance);
                                                        }} else {{
                                                            alert('Speech synthesis not supported in this browser.');
                                                        }}
                                                    }}
                                                    speakText();
                                                </script>
                                                <div style="padding: 10px; background-color: #f0f2f6; border-radius: 5px; margin: 10px 0;">
                                                    <p>🔊 Using browser text-to-speech (fallback mode)</p>
                                                    <button onclick="speakText()" style="padding: 5px 10px; background-color: #ff6b6b; color: white; border: none; border-radius: 3px; cursor: pointer;">🔄 Speak Again</button>
                                                </div>
                                                """
                                                st.components.v1.html(browser_tts_html, height=100)
                                                st.success("🎵 Speech generated using browser TTS!")
                                            elif 'audio_base64' in tts_result and tts_result['audio_base64']:
                                                # Display audio player for server-generated audio
                                                audio_html = f"""
                                                <audio controls autoplay>
                                                    <source src="data:audio/wav;base64,{tts_result['audio_base64']}" type="audio/wav">
                                                    Your browser does not support the audio element.
                                                </audio>
                                                """
                                                st.components.v1.html(audio_html, height=60)
                                                st.success("🎵 Speech generated successfully!")
                                            else:
                                                st.error("Failed to generate speech. Please try again.")
                                        else:
                                            st.error("Failed to generate speech. Please try again.")
                                    except Exception as e:
                                        st.error(f"TTS Error: {str(e)}")
                        
                        with col_audio2:
                            # Additional TTS options (placeholder for future features)
                            st.write("")
                            
                        # Display TTS instructions
                        st.info("💡 **Text-to-Speech Instructions:**\n"
                               "1. Click 'Speak Summary' to generate audio\n"
                               "2. Audio will play automatically when ready\n"
                               "3. Adjust speech speed with the slider")
    
    with tab2:
        st.markdown("### Detailed Analysis")
        st.info("Detailed analysis feature coming soon!")
    
    with tab3:
        st.markdown("### Saved Summaries")
        st.info("Saved summaries feature coming soon!")

def show_image_generator_interface():
    """Image generator interface"""
    st.title("🎨 Image Generator")
    st.markdown("Generate visual content from your documents.")
    
    if not st.session_state.uploaded_files:
        st.warning("⚠️ Please upload PDF documents first using the sidebar.")
        return
    
    # Initialize image generator
    if 'image_generator' not in st.session_state:
        st.session_state.image_generator = ImageGenerator()
    
    # Create tabs
    tab1, tab2, tab3 = st.tabs(["🧠 Mind Maps", "📊 Charts", "📅 Timelines"])
    
    with tab1:
        st.markdown("### Mind Map Generator")
        st.info("Mind map generation feature coming soon!")
    
    with tab2:
        st.markdown("### Chart Generator")
        st.info("Chart generation feature coming soon!")
    
    with tab3:
        st.markdown("### Timeline Generator")
        st.info("Timeline generation feature coming soon!")


def show_mock_tests_interface():
    """Mock tests interface"""
    st.title("📝 Mock Tests")
    st.markdown("Create and take comprehensive practice tests.")
    
    if not st.session_state.uploaded_files:
        st.warning("⚠️ Please upload PDF documents first using the sidebar.")
        return
    
    # Initialize mock test generator
    if 'mock_test_generator' not in st.session_state:
        st.session_state.mock_test_generator = MockTestGenerator()
    
    # Tabs for different test operations
    tab1, tab2, tab3, tab4 = st.tabs(["🎯 Create Test", "📝 Take Test", "📊 Results", "📚 Test Library"])
    
    with tab1:
        st.markdown("### Create Mock Test")
        
        # Document selection
        file_names = [f.name for f in st.session_state.uploaded_files]
        selected_files = st.multiselect(
            "Select documents for test creation:",
            file_names,
            default=file_names[:1] if file_names else []
        )
        
        if not selected_files:
            st.warning("Please select at least one document.")
            return
        
        # Test configuration
        col1, col2 = st.columns(2)
        with col1:
            test_name = st.text_input("Test Name:", value=f"Mock Test {len(st.session_state.get('mock_tests', [])) + 1}")
            total_questions = st.number_input("Total Questions:", min_value=5, max_value=50, value=20)
            time_limit = st.number_input("Time Limit (minutes):", min_value=10, max_value=180, value=60)
            difficulty = st.selectbox("Difficulty Level:", ["easy", "medium", "hard"], index=1)
        
        with col2:
            st.markdown("**Question Distribution:**")
            mcq_percent = st.slider("Multiple Choice %:", 0, 100, 60)
            tf_percent = st.slider("True/False %:", 0, 100 - mcq_percent, 20)
            fill_percent = st.slider("Fill in Blank %:", 0, 100 - mcq_percent - tf_percent, 10)
            short_percent = 100 - mcq_percent - tf_percent - fill_percent
            st.write(f"Short Answer: {short_percent}%")
        
        # Validate distribution
        if mcq_percent + tf_percent + fill_percent > 100:
            st.error("Question distribution cannot exceed 100%")
            return
        
        if st.button("🎯 Generate Mock Test", type="primary"):
            with st.spinner("Creating mock test..."):
                # Extract text from selected documents
                combined_text = ""
                
                for file_name in selected_files:
                    file_obj = next(
                        (f for f in st.session_state.uploaded_files if f.name == file_name),
                        None
                    )
                    if file_obj:
                        text = st.session_state.file_processor.extract_text_from_uploaded_file(file_obj)
                        combined_text += f"\n\n{text}"
                
                # Calculate question counts
                mcq_count = int(total_questions * mcq_percent / 100)
                tf_count = int(total_questions * tf_percent / 100)
                fill_count = int(total_questions * fill_percent / 100)
                short_count = total_questions - mcq_count - tf_count - fill_count
                
                # Generate test
                test_config = {
                    'mcq': mcq_count,
                    'true_false': tf_count,
                    'fill_blank': fill_count,
                    'short_answer': short_count
                }
                
                # Create test configuration for the mock test generator
                mock_test_config = {
                    'total_questions': total_questions,
                    'duration_minutes': time_limit,
                    'question_distribution': {
                        'multiple_choice': mcq_count / total_questions,
                        'true_false': tf_count / total_questions,
                        'fill_blank': fill_count / total_questions,
                        'short_answer': short_count / total_questions
                    },
                    'difficulty_distribution': {
                        'easy': 0.3,
                        'medium': 0.5,
                        'hard': 0.2
                    },
                    'passing_score': 70
                }
                
                test_result = st.session_state.mock_test_generator.create_mock_test(
                    content=combined_text,
                    test_config=mock_test_config,
                    test_name=test_name,
                    subject=f"Study Material - {difficulty.title()}"
                )
                
                test_id = test_result.get('test_id') if test_result else None
                
                if test_id:
                    st.success(f"✅ Mock test '{test_name}' created successfully!")
                    st.info(f"Test ID: {test_id}")
                    
                    # Show test preview
                    test_data = st.session_state.mock_test_generator.load_test(test_id)
                    if test_data:
                        st.markdown("### 📋 Test Preview")
                        st.markdown(f"**Questions:** {len(test_data['questions'])}")
                        st.markdown(f"**Time Limit:** {test_data['time_limit_minutes']} minutes")
                        st.markdown(f"**Difficulty:** {test_data['difficulty'].title()}")
                        
                        # Show first few questions as preview
                        with st.expander("Preview Questions (First 3)"):
                            for i, question in enumerate(test_data['questions'][:3]):
                                st.markdown(f"**Q{i+1}. {question['question']}**")
                                if question['type'] == 'multiple_choice':
                                    for j, option in enumerate(question['options']):
                                        st.markdown(f"   {chr(65+j)}. {option}")
                                elif question['type'] == 'true_false':
                                    st.markdown("   A. True\n   B. False")
                                st.markdown("---")
                else:
                    st.error("Failed to create test. Please try again.")
    
    with tab2:
        st.markdown("### Take Mock Test")
        
        # Get available tests
        if 'mock_tests' not in st.session_state:
            st.session_state.mock_tests = {}
        
        available_tests = list(st.session_state.mock_tests.keys())
        
        if not available_tests:
            st.info("📝 No tests available. Create a test first!")
            return
        
        # Test selection
        selected_test_id = st.selectbox("Select a test to take:", available_tests)
        test_data = st.session_state.mock_test_generator.load_test(selected_test_id)
        
        if not test_data:
            st.error("Test not found!")
            return
        
        # Display test info
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Questions", len(test_data['questions']))
        with col2:
            st.metric("Time Limit", f"{test_data['time_limit_minutes']} min")
        with col3:
            st.metric("Difficulty", test_data['difficulty'].title())
        
        # Test session management
        session_key = f"test_session_{selected_test_id}"
        
        if session_key not in st.session_state:
            if st.button("🚀 Start Test", type="primary"):
                st.session_state[session_key] = {
                    'started': True,
                    'start_time': time.time(),
                    'answers': {},
                    'current_question': 0
                }
                st.rerun()
        else:
            session = st.session_state[session_key]
            
            # Check time limit
            elapsed_time = time.time() - session['start_time']
            remaining_time = (test_data['time_limit_minutes'] * 60) - elapsed_time
            
            if remaining_time <= 0:
                st.error("⏰ Time's up! Submitting test automatically.")
                # Auto-submit test
                time_taken_minutes = test_data['time_limit_minutes']  # Full time used
                result = st.session_state.mock_test_generator.evaluate_test_submission(
                    selected_test_id, session['answers'], time_taken_minutes
                )
                st.session_state[f"result_{selected_test_id}"] = result
                del st.session_state[session_key]
                st.rerun()
            
            # Display timer
            minutes_left = int(remaining_time // 60)
            seconds_left = int(remaining_time % 60)
            st.markdown(f"### ⏱️ Time Remaining: {minutes_left:02d}:{seconds_left:02d}")
            
            # Progress bar
            progress = len(session['answers']) / len(test_data['questions'])
            st.progress(progress)
            st.markdown(f"Progress: {len(session['answers'])}/{len(test_data['questions'])} questions answered")
            
            # Question navigation
            col1, col2, col3 = st.columns([1, 2, 1])
            with col1:
                if st.button("⬅️ Previous") and session['current_question'] > 0:
                    session['current_question'] -= 1
                    st.rerun()
            
            with col3:
                if st.button("➡️ Next") and session['current_question'] < len(test_data['questions']) - 1:
                    session['current_question'] += 1
                    st.rerun()
            
            # Current question
            current_q = session['current_question']
            question = test_data['questions'][current_q]
            
            st.markdown(f"### Question {current_q + 1} of {len(test_data['questions'])}")
            st.markdown(f"**{question['question']}**")
            
            # Answer input based on question type
            answer_key = f"q_{current_q}"
            
            if question['type'] == 'multiple_choice':
                answer = st.radio(
                    "Select your answer:",
                    question['options'],
                    key=f"answer_{current_q}",
                    index=None if answer_key not in session['answers'] else question['options'].index(session['answers'][answer_key])
                )
                if answer:
                    session['answers'][answer_key] = answer
            
            elif question['type'] == 'true_false':
                answer = st.radio(
                    "Select your answer:",
                    ["True", "False"],
                    key=f"answer_{current_q}",
                    index=None if answer_key not in session['answers'] else (["True", "False"].index(session['answers'][answer_key]) if session['answers'][answer_key] in ["True", "False"] else None)
                )
                if answer:
                    session['answers'][answer_key] = answer
            
            elif question['type'] == 'fill_blank':
                answer = st.text_input(
                    "Fill in the blank:",
                    value=session['answers'].get(answer_key, ""),
                    key=f"answer_{current_q}"
                )
                if answer:
                    session['answers'][answer_key] = answer
            
            elif question['type'] == 'short_answer':
                answer = st.text_area(
                    "Your answer:",
                    value=session['answers'].get(answer_key, ""),
                    key=f"answer_{current_q}"
                )
                if answer:
                    session['answers'][answer_key] = answer
            
            # Submit test
            st.markdown("---")
            if st.button("📤 Submit Test", type="primary"):
                if len(session['answers']) < len(test_data['questions']):
                    unanswered = len(test_data['questions']) - len(session['answers'])
                    if not st.checkbox(f"⚠️ Submit with {unanswered} unanswered questions?"):
                        st.warning(f"You have {unanswered} unanswered questions.")
                        return
                
                # Evaluate test
                time_taken = (datetime.now() - session['start_time']).total_seconds() / 60
                result = st.session_state.mock_test_generator.evaluate_test_submission(
                    selected_test_id, session['answers'], time_taken
                )
                st.session_state[f"result_{selected_test_id}"] = result
                del st.session_state[session_key]
                st.success("✅ Test submitted successfully!")
                st.rerun()
    
    with tab3:
        st.markdown("### Test Results")
        
        # Get all results
        result_keys = [key for key in st.session_state.keys() if key.startswith("result_")]
        
        if not result_keys:
            st.info("📊 No test results yet. Take a test first!")
            return
        
        # Display results
        for result_key in result_keys:
            result = st.session_state[result_key]
            test_id = result_key.replace("result_", "")
            
            with st.expander(f"📋 {result['test_name']} - Score: {result['score']:.1f}%"):
                # Overall statistics
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Score", f"{result['score']:.1f}%")
                with col2:
                    st.metric("Correct", f"{result['correct_answers']}/{result['total_questions']}")
                with col3:
                    st.metric("Time Taken", f"{result['time_taken_minutes']:.1f} min")
                with col4:
                    grade = "A" if result['score'] >= 90 else "B" if result['score'] >= 80 else "C" if result['score'] >= 70 else "D" if result['score'] >= 60 else "F"
                    st.metric("Grade", grade)
                
                # Question-wise results
                st.markdown("### 📝 Detailed Results")
                for i, q_result in enumerate(result['question_results']):
                    status_icon = "✅" if q_result['correct'] else "❌"
                    st.markdown(f"**{status_icon} Q{i+1}: {q_result['question']}**")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown(f"**Your Answer:** {q_result['user_answer'] or 'Not answered'}")
                    with col2:
                        st.markdown(f"**Correct Answer:** {q_result['correct_answer']}")
                    
                    if q_result['feedback']:
                        st.markdown(f"**Feedback:** {q_result['feedback']}")
                    
                    st.markdown("---")
                
                # Export results
                if st.button(f"📤 Export Results", key=f"export_{test_id}"):
                    export_content = f"# Test Results: {result['test_name']}\n\n"
                    export_content += f"**Score:** {result['score']:.1f}%\n"
                    export_content += f"**Correct Answers:** {result['correct_answers']}/{result['total_questions']}\n"
                    export_content += f"**Time Taken:** {result['time_taken_minutes']:.1f} minutes\n\n"
                    
                    for i, q_result in enumerate(result['question_results']):
                        status = "✅ Correct" if q_result['correct'] else "❌ Incorrect"
                        export_content += f"## Q{i+1}: {q_result['question']} ({status})\n"
                        export_content += f"**Your Answer:** {q_result['user_answer'] or 'Not answered'}\n"
                        export_content += f"**Correct Answer:** {q_result['correct_answer']}\n"
                        if q_result['feedback']:
                            export_content += f"**Feedback:** {q_result['feedback']}\n"
                        export_content += "\n"
                    
                    st.download_button(
                        "Download Results",
                        export_content,
                        f"test_results_{test_id}.md",
                        "text/markdown",
                        key=f"download_{test_id}"
                    )
    
    with tab4:
        st.markdown("### Test Library")
        
        if not st.session_state.get('mock_tests'):
            st.info("📚 No tests in library. Create some tests first!")
            return
        
        # Display all tests
        for test_id, test_data in st.session_state.mock_tests.items():
            with st.expander(f"📝 {test_data['name']}"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"**Questions:** {len(test_data['questions'])}")
                    st.markdown(f"**Difficulty:** {test_data['difficulty'].title()}")
                with col2:
                    st.markdown(f"**Time Limit:** {test_data['time_limit_minutes']} min")
                    st.markdown(f"**Created:** {test_data.get('created_at', 'Unknown')}")
                with col3:
                    # Test statistics
                    stats = st.session_state.mock_test_generator.get_test_statistics(test_id)
                    if stats:
                        st.markdown(f"**Times Taken:** {stats.get('attempts', 0)}")
                        st.markdown(f"**Avg Score:** {stats.get('average_score', 0):.1f}%")
                
                # Action buttons
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button(f"📝 Take Test", key=f"take_{test_id}"):
                        st.session_state.selected_tab = "Take Test"
                        st.rerun()
                
                with col2:
                    # Export test
                    export_content = f"# {test_data['name']}\n\n"
                    export_content += f"**Time Limit:** {test_data['time_limit_minutes']} minutes\n"
                    export_content += f"**Difficulty:** {test_data['difficulty'].title()}\n\n"
                    
                    for i, question in enumerate(test_data['questions']):
                        export_content += f"## Q{i+1}: {question['question']}\n"
                        if question['type'] == 'multiple_choice':
                            for j, option in enumerate(question['options']):
                                export_content += f"{chr(65+j)}. {option}\n"
                        elif question['type'] == 'true_false':
                            export_content += "A. True\nB. False\n"
                        export_content += f"\n**Answer:** {question['answer']}\n\n"
                    
                    st.download_button(
                        "📤 Export",
                        export_content,
                        f"test_{test_id}.md",
                        "text/markdown",
                        key=f"export_test_{test_id}"
                    )
                
                with col3:
                    if st.button(f"🗑️ Delete", key=f"delete_{test_id}"):
                        if st.session_state.get(f'confirm_delete_{test_id}', False):
                            del st.session_state.mock_tests[test_id]
                            # Also delete any results for this test
                            result_key = f"result_{test_id}"
                            if result_key in st.session_state:
                                del st.session_state[result_key]
                            st.session_state[f'confirm_delete_{test_id}'] = False
                            st.success("Test deleted!")
                            st.rerun()
                        else:
                            st.session_state[f'confirm_delete_{test_id}'] = True
                            st.warning("Click again to confirm deletion.")
        
        # Batch operations
        if len(st.session_state.mock_tests) > 1:
            st.markdown("---")
            st.markdown("### 🔧 Batch Operations")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📤 Export All Tests"):
                    all_tests = ""
                    for test_id, test_data in st.session_state.mock_tests.items():
                        all_tests += f"\n\n# {test_data['name']}\n\n"
                        all_tests += f"**Time Limit:** {test_data['time_limit_minutes']} minutes\n"
                        all_tests += f"**Difficulty:** {test_data['difficulty'].title()}\n\n"
                        
                        for i, question in enumerate(test_data['questions']):
                            all_tests += f"## Q{i+1}: {question['question']}\n"
                            if question['type'] == 'multiple_choice':
                                for j, option in enumerate(question['options']):
                                    all_tests += f"{chr(65+j)}. {option}\n"
                            elif question['type'] == 'true_false':
                                all_tests += "A. True\nB. False\n"
                            all_tests += f"\n**Answer:** {question['answer']}\n\n"
                    
                    st.download_button(
                        "Download All Tests",
                        all_tests,
                        "all_tests.md",
                        "text/markdown"
                    )


def show_flashcards_interface():
    """Flashcard generator and study interface"""
    st.title("🃏 Flashcards")
    st.markdown("Generate and study with AI-powered flashcards.")
    
    if not st.session_state.uploaded_files:
        st.warning("⚠️ Please upload PDF documents first using the sidebar.")
        return
    
    # Initialize flashcard generator
    if 'flashcard_generator' not in st.session_state:
        st.session_state.flashcard_generator = FlashcardGenerator()
    
    # Tabs for different flashcard features
    tab1, tab2, tab3 = st.tabs(["📚 Generate", "🎯 Study", "📊 Progress"])
    
    with tab1:
        st.markdown("### Generate Flashcards")
        
        # Document selection
        file_names = [f.name for f in st.session_state.uploaded_files]
        selected_file = st.selectbox("Choose document:", file_names)
        
        # Generation options
        col1, col2 = st.columns(2)
        with col1:
            num_flashcards = st.slider("Number of flashcards:", 5, 50, 15)
            difficulty = st.selectbox("Difficulty:", ["easy", "medium", "hard"])
        
        with col2:
            focus_area = st.text_input("Focus area (optional):", placeholder="e.g., key concepts, definitions")
            card_type = st.selectbox("Card type:", ["question_answer", "definition_term", "concept_explanation"])
        
        if st.button("🎯 Generate Flashcards", type="primary"):
            with st.spinner("Generating flashcards..."):
                try:
                    # Get selected file content
                    selected_file_obj = next(f for f in st.session_state.uploaded_files if f.name == selected_file)
                    
                    # Process file and extract text using universal file processor
                    text_content = st.session_state.file_processor.extract_text_from_uploaded_file(selected_file_obj)
                    
                    # Generate flashcards
                    flashcards = st.session_state.flashcard_generator.generate_flashcards_from_text(
                        text_content,
                        num_cards=num_flashcards
                    )
                    
                    if flashcards:
                        # Store in session state
                        if 'generated_flashcards' not in st.session_state:
                            st.session_state.generated_flashcards = []
                        
                        flashcard_set = {
                            'id': len(st.session_state.generated_flashcards),
                            'title': f"Flashcards from {selected_file}",
                            'cards': flashcards,
                            'source': selected_file,
                            'created_at': str(pd.Timestamp.now()),
                            'difficulty': difficulty,
                            'focus_area': focus_area
                        }
                        
                        st.session_state.generated_flashcards.append(flashcard_set)
                        st.success(f"✅ Generated {len(flashcards)} flashcards successfully!")
                        
                        # Preview first few cards
                        st.markdown("### 👀 Preview")
                        for i, card in enumerate(flashcards[:3]):
                            with st.expander(f"Card {i+1}: {card['question'][:50]}..."):
                                st.markdown(f"**Question:** {card['question']}")
                                st.markdown(f"**Answer:** {card['answer']}")
                    else:
                        st.error("Failed to generate flashcards. Please try again.")
                        
                except Exception as e:
                    st.error(f"Error generating flashcards: {str(e)}")
    
    with tab2:
        st.markdown("### Study Flashcards")
        
        if 'generated_flashcards' not in st.session_state or not st.session_state.generated_flashcards:
            st.info("📚 No flashcards available. Generate some first!")
            return
        
        # Select flashcard set
        flashcard_sets = [(f"Set {i+1}: {fc['title']}", i) for i, fc in enumerate(st.session_state.generated_flashcards)]
        selected_set_name, selected_set_idx = st.selectbox(
            "Choose flashcard set:",
            flashcard_sets,
            format_func=lambda x: x[0]
        )
        
        selected_set = st.session_state.generated_flashcards[selected_set_idx]
        
        # Study mode
        if 'study_session' not in st.session_state:
            st.session_state.study_session = {
                'current_card': 0,
                'show_answer': False,
                'correct_answers': 0,
                'total_attempts': 0
            }
        
        cards = selected_set['cards']
        current_idx = st.session_state.study_session['current_card']
        
        if current_idx < len(cards):
            current_card = cards[current_idx]
            
            # Progress
            progress = (current_idx + 1) / len(cards)
            st.progress(progress)
            st.markdown(f"Card {current_idx + 1} of {len(cards)}")
            
            # Card display
            st.markdown("### 🃏 Flashcard")
            
            # Front of card
            st.markdown(f"**Question/Term:**")
            st.markdown(f"### {current_card['question']}")
            
            # Show answer button
            if not st.session_state.study_session['show_answer']:
                if st.button("🔍 Show Answer", type="primary"):
                    st.session_state.study_session['show_answer'] = True
                    st.rerun()
            else:
                # Back of card
                st.markdown(f"**Answer/Definition:**")
                st.markdown(f"### {current_card['answer']}")
                
                # Self-assessment
                st.markdown("### How well did you know this?")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if st.button("❌ Didn't Know", use_container_width=True):
                        st.session_state.study_session['total_attempts'] += 1
                        st.session_state.study_session['current_card'] += 1
                        st.session_state.study_session['show_answer'] = False
                        st.rerun()
                
                with col2:
                    if st.button("🤔 Partially Knew", use_container_width=True):
                        st.session_state.study_session['total_attempts'] += 1
                        st.session_state.study_session['correct_answers'] += 0.5
                        st.session_state.study_session['current_card'] += 1
                        st.session_state.study_session['show_answer'] = False
                        st.rerun()
                
                with col3:
                    if st.button("✅ Knew It", use_container_width=True):
                        st.session_state.study_session['total_attempts'] += 1
                        st.session_state.study_session['correct_answers'] += 1
                        st.session_state.study_session['current_card'] += 1
                        st.session_state.study_session['show_answer'] = False
                        st.rerun()
        else:
            # Study session complete
            st.success("🎉 Study session complete!")
            
            # Results
            accuracy = (st.session_state.study_session['correct_answers'] / st.session_state.study_session['total_attempts']) * 100
            st.markdown(f"### 📊 Results")
            st.markdown(f"**Accuracy:** {accuracy:.1f}%")
            st.markdown(f"**Cards Studied:** {st.session_state.study_session['total_attempts']}")
            
            # Reset session
            if st.button("🔄 Study Again"):
                st.session_state.study_session = {
                    'current_card': 0,
                    'show_answer': False,
                    'correct_answers': 0,
                    'total_attempts': 0
                }
                st.rerun()
    
    with tab3:
        st.markdown("### Flashcard Progress")
        
        if 'generated_flashcards' not in st.session_state or not st.session_state.generated_flashcards:
            st.info("📊 No flashcard data available yet.")
            return
        
        # Statistics
        total_sets = len(st.session_state.generated_flashcards)
        total_cards = sum(len(fc['cards']) for fc in st.session_state.generated_flashcards)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Sets", total_sets)
        with col2:
            st.metric("Total Cards", total_cards)
        with col3:
            if 'study_session' in st.session_state and st.session_state.study_session['total_attempts'] > 0:
                accuracy = (st.session_state.study_session['correct_answers'] / st.session_state.study_session['total_attempts']) * 100
                st.metric("Last Accuracy", f"{accuracy:.1f}%")
            else:
                st.metric("Last Accuracy", "N/A")
        
        # Flashcard sets overview
        st.markdown("### 📚 Your Flashcard Sets")
        for i, fc_set in enumerate(st.session_state.generated_flashcards):
            with st.expander(f"Set {i+1}: {fc_set['title']}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(f"**Cards:** {len(fc_set['cards'])}")
                    st.markdown(f"**Source:** {fc_set['source']}")
                    st.markdown(f"**Difficulty:** {fc_set['difficulty']}")
                
                with col2:
                    st.markdown(f"**Created:** {fc_set['created_at'][:19]}")
                    if fc_set['focus_area']:
                        st.markdown(f"**Focus:** {fc_set['focus_area']}")
                
                # Export option
                if st.button(f"📤 Export Set {i+1}", key=f"export_fc_{i}"):
                    export_content = f"# {fc_set['title']}\n\n"
                    for j, card in enumerate(fc_set['cards']):
                        export_content += f"## Card {j+1}\n**Q:** {card['question']}\n**A:** {card['answer']}\n\n"
                    
                    st.download_button(
                        "Download Flashcards",
                        export_content,
                        f"flashcards_set_{i+1}.md",
                        "text/markdown",
                        key=f"download_fc_{i}"
                    )


def show_quiz_interface():
    """Quiz generator and taking interface"""
    st.title("❓ Quiz Generator")
    st.markdown("Generate and take AI-powered quizzes from your documents.")
    
    if not st.session_state.uploaded_files:
        st.warning("⚠️ Please upload PDF documents first using the sidebar.")
        return
    
    # Initialize quiz generator
    if 'quiz_generator' not in st.session_state:
        st.session_state.quiz_generator = QuizGenerator()
    
    # Tabs for different quiz features
    tab1, tab2, tab3 = st.tabs(["📝 Generate", "🎯 Take Quiz", "📊 Results"])
    
    with tab1:
        st.markdown("### Generate Quiz")
        
        # Document selection
        file_names = [f.name for f in st.session_state.uploaded_files]
        selected_file = st.selectbox("Choose document:", file_names, key="quiz_file")
        
        # Quiz options
        col1, col2 = st.columns(2)
        with col1:
            num_questions = st.slider("Number of questions:", 5, 30, 10)
            quiz_type = st.selectbox("Quiz type:", ["multiple_choice", "true_false", "mixed"])
        
        with col2:
            difficulty = st.selectbox("Difficulty:", ["easy", "medium", "hard"], key="quiz_difficulty")
            focus_topic = st.text_input("Focus topic (optional):", placeholder="e.g., key concepts, definitions")
        
        if st.button("📝 Generate Quiz", type="primary"):
            with st.spinner("Generating quiz questions..."):
                try:
                    # Get selected file content
                    selected_file_obj = next(f for f in st.session_state.uploaded_files if f.name == selected_file)
                    
                    # Process file and extract text using universal file processor
                    text_content = st.session_state.file_processor.extract_text_from_uploaded_file(selected_file_obj)
                    
                    # Generate quiz
                    if quiz_type == "multiple_choice":
                        quiz_result = st.session_state.quiz_generator.generate_multiple_choice_quiz(
                            text_content,
                            num_questions=num_questions,
                            difficulty=difficulty
                        )
                        quiz_questions = quiz_result.get('questions', []) if isinstance(quiz_result, dict) else quiz_result
                    elif quiz_type == "true_false":
                        quiz_result = st.session_state.quiz_generator.generate_true_false_quiz(
                            text_content,
                            num_questions=num_questions,
                            difficulty=difficulty
                        )
                        quiz_questions = quiz_result.get('questions', []) if isinstance(quiz_result, dict) else quiz_result
                    else:  # mixed
                        mc_result = st.session_state.quiz_generator.generate_multiple_choice_quiz(
                            text_content,
                            num_questions=num_questions//2,
                            difficulty=difficulty
                        )
                        tf_result = st.session_state.quiz_generator.generate_true_false_quiz(
                            text_content,
                            num_questions=num_questions//2,
                            difficulty=difficulty
                        )
                        mc_questions = mc_result.get('questions', []) if isinstance(mc_result, dict) else mc_result
                        tf_questions = tf_result.get('questions', []) if isinstance(tf_result, dict) else tf_result
                        quiz_questions = mc_questions + tf_questions
                    
                    if quiz_questions:
                        # Store in session state
                        if 'generated_quizzes' not in st.session_state:
                            st.session_state.generated_quizzes = []
                        
                        quiz_data = {
                            'id': len(st.session_state.generated_quizzes),
                            'title': f"Quiz from {selected_file}",
                            'questions': quiz_questions,
                            'source': selected_file,
                            'created_at': str(pd.Timestamp.now()),
                            'difficulty': difficulty,
                            'type': quiz_type,
                            'focus_topic': focus_topic
                        }
                        
                        st.session_state.generated_quizzes.append(quiz_data)
                        st.success(f"✅ Generated {len(quiz_questions)} questions successfully!")
                        
                        # Preview first few questions
                        st.markdown("### 👀 Preview")
                        for i, question in enumerate(quiz_questions[:3]):
                            with st.expander(f"Question {i+1}: {question.get('question', 'No question')[:50]}..."):
                                st.markdown(f"**Q:** {question.get('question', 'No question')}")
                                question_type = question.get('type', 'multiple_choice')
                                if question_type == 'multiple_choice':
                                    options = question.get('options', [])
                                    for j, option in enumerate(options):
                                        st.markdown(f"{chr(65+j)}. {option}")
                                elif question_type == 'true_false':
                                    st.markdown("A. True\nB. False")
                                st.markdown(f"**Answer:** {question.get('answer', 'No answer')}")
                    else:
                        st.error("Failed to generate quiz. Please try again.")
                        
                except Exception as e:
                    st.error(f"Error generating quiz: {str(e)}")
    
    with tab2:
        st.markdown("### Take Quiz")
        
        if 'generated_quizzes' not in st.session_state or not st.session_state.generated_quizzes:
            st.info("📝 No quizzes available. Generate some first!")
            return
        
        # Select quiz
        quiz_options = [(f"Quiz {i+1}: {quiz['title']}", i) for i, quiz in enumerate(st.session_state.generated_quizzes)]
        selected_quiz_name, selected_quiz_idx = st.selectbox(
            "Choose quiz:",
            quiz_options,
            format_func=lambda x: x[0]
        )
        
        selected_quiz = st.session_state.generated_quizzes[selected_quiz_idx]
        
        # Quiz session
        if 'quiz_session' not in st.session_state:
            st.session_state.quiz_session = {
                'current_question': 0,
                'answers': {},
                'started': False,
                'completed': False
            }
        
        if not st.session_state.quiz_session['started']:
            st.markdown(f"### 📋 {selected_quiz['title']}")
            st.markdown(f"**Questions:** {len(selected_quiz['questions'])}")
            st.markdown(f"**Difficulty:** {selected_quiz['difficulty']}")
            st.markdown(f"**Type:** {selected_quiz['type']}")
            
            if st.button("▶️ Start Quiz", type="primary"):
                st.session_state.quiz_session['started'] = True
                st.rerun()
        
        elif not st.session_state.quiz_session['completed']:
            questions = selected_quiz['questions']
            current_idx = st.session_state.quiz_session['current_question']
            
            # Check if questions list is empty or not a list
            if not questions:
                st.error("No questions available in this quiz. Please generate a new quiz.")
                if st.button("🔄 Reset Quiz"):
                    st.session_state.quiz_session = {
                        'current_question': 0,
                        'answers': {},
                        'started': False,
                        'completed': False
                    }
                    st.rerun()
                return
            
            if current_idx < len(questions):
                # Handle both list and dictionary formats
                if isinstance(questions, list):
                    current_q = questions[current_idx]
                elif isinstance(questions, dict):
                    # If questions is a dict, try to get by index or convert to list
                    if str(current_idx) in questions:
                        current_q = questions[str(current_idx)]
                    elif current_idx in questions:
                        current_q = questions[current_idx]
                    else:
                        # Convert dict values to list and access by index
                        question_list = list(questions.values())
                        if current_idx < len(question_list):
                            current_q = question_list[current_idx]
                        else:
                            st.error("Question index out of range")
                            return
                else:
                    st.error(f"Unexpected questions format: {type(questions)}")
                    return
                
                # Progress
                progress = (current_idx + 1) / len(questions)
                st.progress(progress)
                st.markdown(f"Question {current_idx + 1} of {len(questions)}")
                
                # Question
                st.markdown(f"### {current_q['question']}")
                
                # Answer options
                answer_key = f"q_{current_idx}"
                
                # Check if question has type field, default to multiple_choice if missing
                question_type = current_q.get('type', 'multiple_choice')
                
                if question_type == 'multiple_choice':
                    # Ensure options exist, provide default if missing
                    options = current_q.get('options', ['Option A', 'Option B', 'Option C', 'Option D'])
                    answer = st.radio(
                        "Choose your answer:",
                        options,
                        key=answer_key
                    )
                elif question_type == 'true_false':
                    answer = st.radio(
                        "Choose your answer:",
                        ["True", "False"],
                        key=answer_key
                    )
                else:
                    # Fallback for unknown question types
                    st.error(f"Unknown question type: {question_type}")
                    answer = None
                
                # Navigation
                col1, col2 = st.columns(2)
                with col1:
                    if current_idx > 0 and st.button("⬅️ Previous"):
                        st.session_state.quiz_session['current_question'] -= 1
                        st.rerun()
                
                with col2:
                    if answer:
                        st.session_state.quiz_session['answers'][current_idx] = answer
                        
                        if current_idx < len(questions) - 1:
                            if st.button("➡️ Next"):
                                st.session_state.quiz_session['current_question'] += 1
                                st.rerun()
                        else:
                            if st.button("✅ Submit Quiz", type="primary"):
                                st.session_state.quiz_session['completed'] = True
                                st.rerun()
        
        else:
            # Quiz completed - show results
            st.success("🎉 Quiz completed!")
            
            questions = selected_quiz['questions']
            answers = st.session_state.quiz_session['answers']
            
            # Calculate score
            correct = 0
            for i, question in enumerate(questions):
                if i in answers and answers[i] == question['answer']:
                    correct += 1
            
            score_percentage = (correct / len(questions)) * 100
            
            # Display results
            st.markdown(f"### 📊 Results")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Score", f"{score_percentage:.1f}%")
            with col2:
                st.metric("Correct", f"{correct}/{len(questions)}")
            with col3:
                if score_percentage >= 80:
                    st.metric("Grade", "🏆 Excellent")
                elif score_percentage >= 60:
                    st.metric("Grade", "👍 Good")
                else:
                    st.metric("Grade", "📚 Needs Review")
            
            # Detailed results
            st.markdown("### 📋 Detailed Results")
            for i, question in enumerate(questions):
                user_answer = answers.get(i, "Not answered")
                correct_answer = question['answer']
                is_correct = user_answer == correct_answer
                
                with st.expander(f"Question {i+1} {'✅' if is_correct else '❌'}"):
                    st.markdown(f"**Q:** {question['question']}")
                    st.markdown(f"**Your answer:** {user_answer}")
                    st.markdown(f"**Correct answer:** {correct_answer}")
                    if not is_correct:
                        st.markdown(f"**Explanation:** {question.get('explanation', 'No explanation available')}")
            
            # Reset quiz
            if st.button("🔄 Retake Quiz"):
                st.session_state.quiz_session = {
                    'current_question': 0,
                    'answers': {},
                    'started': False,
                    'completed': False
                }
                st.rerun()
    
    with tab3:
        st.markdown("### Quiz Results & History")
        
        if 'generated_quizzes' not in st.session_state or not st.session_state.generated_quizzes:
            st.info("📊 No quiz data available yet.")
            return
        
        # Statistics
        total_quizzes = len(st.session_state.generated_quizzes)
        total_questions = sum(len(quiz['questions']) for quiz in st.session_state.generated_quizzes)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Quizzes", total_quizzes)
        with col2:
            st.metric("Total Questions", total_questions)
        
        # Quiz overview
        st.markdown("### 📝 Your Quizzes")
        for i, quiz in enumerate(st.session_state.generated_quizzes):
            with st.expander(f"Quiz {i+1}: {quiz['title']}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(f"**Questions:** {len(quiz['questions'])}")
                    st.markdown(f"**Source:** {quiz['source']}")
                    st.markdown(f"**Type:** {quiz['type']}")
                
                with col2:
                    st.markdown(f"**Difficulty:** {quiz['difficulty']}")
                    st.markdown(f"**Created:** {quiz['created_at'][:19]}")
                    if quiz['focus_topic']:
                        st.markdown(f"**Focus:** {quiz['focus_topic']}")
                
                # Export option
                if st.button(f"📤 Export Quiz {i+1}", key=f"export_quiz_{i}"):
                    export_content = f"# {quiz['title']}\n\n"
                    for j, question in enumerate(quiz['questions']):
                        export_content += f"## Question {j+1}\n{question['question']}\n\n"
                        if question['type'] == 'multiple_choice':
                            for k, option in enumerate(question['options']):
                                export_content += f"{chr(65+k)}. {option}\n"
                        elif question['type'] == 'true_false':
                            export_content += "A. True\nB. False\n"
                        export_content += f"\n**Answer:** {question['answer']}\n\n"
                    
                    st.download_button(
                        "Download Quiz",
                        export_content,
                        f"quiz_{i+1}.md",
                        "text/markdown",
                        key=f"download_quiz_{i}"
                    )


def show_notes_interface():
    """Notes management interface"""
    st.title("📝 Notes Manager")
    st.markdown("Organize and manage your study notes.")
    
    # Initialize notes manager
    if 'notes_manager' not in st.session_state:
        st.session_state.notes_manager = NotesManager()
    
    # Tabs for different note features
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["✏️ Create", "📄 PDF Upload", "📚 Browse", "🔍 Search", "📊 Analytics", "📁 PDF Manager"])
    
    with tab1:
        st.markdown("### Create New Note")
        
        # Note form
        with st.form("note_form"):
            title = st.text_input("Note Title:", placeholder="Enter a descriptive title")
            
            # Content input
            content = st.text_area(
                "Note Content:",
                placeholder="Write your notes here...",
                height=300
            )
            
            # Metadata
            col1, col2 = st.columns(2)
            with col1:
                tags = st.text_input(
                    "Tags (comma-separated):",
                    placeholder="e.g., math, calculus, derivatives"
                )
                category = st.selectbox(
                    "Category:",
                    ["General", "Lecture", "Reading", "Research", "Assignment", "Exam Prep"]
                )
            
            with col2:
                priority = st.selectbox("Priority:", ["Low", "Medium", "High"])
                is_favorite = st.checkbox("Mark as favorite")
            
            # Source information (optional)
            source_file = None
            source_page = None
            
            if st.session_state.uploaded_files:
                with_source = st.checkbox("Link to uploaded document")
                if with_source:
                    file_names = [f.name for f in st.session_state.uploaded_files]
                    source_file = st.selectbox("Source document:", file_names)
                    source_page = st.number_input("Page number (optional):", min_value=1, value=1)
            
            # Submit button
            submitted = st.form_submit_button("💾 Save Note", type="primary")
            
            if submitted:
                if title and content:
                    try:
                        # Process tags
                        tag_list = [tag.strip() for tag in tags.split(",") if tag.strip()] if tags else []
                        
                        # Create note
                        note_id = st.session_state.notes_manager.create_note(
                            title=title,
                            content=content,
                            tags=tag_list,
                            category=category,
                            priority=priority.lower(),
                            is_favorite=is_favorite,
                            source_file=source_file,
                            source_page=source_page
                        )
                        
                        st.success(f"✅ Note '{title}' saved successfully!")
                        
                        # Clear form (rerun to reset)
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"Error saving note: {str(e)}")
                else:
                    st.error("Please provide both title and content.")
    
    with tab2:
        st.markdown("### 📄 Upload PDF Documents")
        st.markdown("Upload and organize your PDF files in one central location for easy access and retrieval.")
        
        # Initialize PDF processor
        if 'pdf_processor' not in st.session_state:
            st.session_state.pdf_processor = PDFProcessor()
        
        # PDF upload section
        uploaded_pdfs = st.file_uploader(
            "Choose any files",
            accept_multiple_files=True,
            help="Upload any file format to organize and store them - PDFs, Word docs, images, spreadsheets, presentations, and more!"
        )
        
        if uploaded_pdfs:
            st.markdown(f"**{len(uploaded_pdfs)} PDF(s) uploaded**")
            
            # Process each PDF
            for pdf_file in uploaded_pdfs:
                with st.expander(f"📄 {pdf_file.name}", expanded=True):
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        st.write(f"**File:** {pdf_file.name}")
                        st.write(f"**Size:** {pdf_file.size / 1024:.1f} KB")
                        
                        # Add tags for organization
                        tags_input = st.text_input(
                            "Tags (comma-separated):",
                            placeholder="e.g., textbook, research, assignment",
                            key=f"tags_{pdf_file.name}"
                        )
                        
                        # Add category selection
                        category = st.selectbox(
                            "Category:",
                            ["Academic", "Research", "Reference", "Textbook", "Assignment", "Personal", "Other"],
                            key=f"category_{pdf_file.name}"
                        )
                    
                    with col2:
                        save_pdf = st.button(
                            f"💾 Save PDF",
                            key=f"save_{pdf_file.name}",
                            type="primary"
                        )
                    
                    if save_pdf:
                        try:
                            with st.spinner(f"Saving {pdf_file.name}..."):
                                # Generate a unique ID for this PDF
                                import uuid
                                pdf_id = str(uuid.uuid4())
                                
                                # Prepare tags
                                tag_list = [tag.strip() for tag in tags_input.split(",") if tag.strip()] if tags_input else []
                                tag_list.append(category.lower())  # Add category as a tag
                                
                                # Save PDF with metadata
                                pdf_file.seek(0)  # Reset file pointer
                                pdf_info = st.session_state.pdf_processor.save_pdf_with_metadata(
                                    pdf_file, 
                                    pdf_id,
                                    {
                                        'original_name': pdf_file.name,
                                        'category': category,
                                        'tags': tag_list,
                                        'file_size': pdf_file.size,
                                        'upload_date': str(pd.Timestamp.now())
                                    }
                                )
                                
                                if pdf_info:
                                    st.success(f"✅ PDF '{pdf_file.name}' saved successfully!")
                                    st.info(f"📁 Saved as: {pdf_info['saved_filename']}")
                                    if tag_list:
                                        st.info(f"🏷️ Tags: {', '.join(tag_list)}")
                                else:
                                    st.error("Failed to save PDF. Please try again.")
                                    
                        except Exception as e:
                            st.error(f"Error saving {pdf_file.name}: {str(e)}")
        
        # Instructions
        st.markdown("---")
        st.markdown("### 💡 Tips for PDF Organization")
        st.markdown("""
        - **Supported formats:** PDF files only
        - **Organization:** Use tags and categories to organize your PDFs
        - **Storage:** All PDFs are stored securely in your local data folder
        - **Retrieval:** Access your PDFs anytime through the PDF Manager tab
        - **Categories:** Choose appropriate categories for better organization
        - **Tags:** Add relevant tags to make searching easier
        """)
    
    with tab3:
        st.markdown("### Browse Notes")
        
        # Filter and sort options
        col1, col2, col3 = st.columns(3)
        with col1:
            category_filter = st.selectbox(
                "Filter by category:",
                ["All"] + ["General", "Lecture", "Reading", "Research", "Assignment", "Exam Prep"]
            )
        
        with col2:
            priority_filter = st.selectbox(
                "Filter by priority:",
                ["All", "High", "Medium", "Low"]
            )
        
        with col3:
            sort_by = st.selectbox(
                "Sort by:",
                ["Recent", "Oldest", "Title A-Z", "Title Z-A", "Priority"]
            )
        
        # Additional filters
        col1, col2 = st.columns(2)
        with col1:
            favorites_only = st.checkbox("Show favorites only")
        with col2:
            with_source_only = st.checkbox("Show notes with sources only")
        
        # Get notes with filters
        try:
            notes = st.session_state.notes_manager.get_notes(
                category=None if category_filter == "All" else category_filter.lower(),
                priority=None if priority_filter == "All" else priority_filter.lower(),
                favorites_only=favorites_only
            )
            
            # Apply additional filters
            if with_source_only:
                notes = [note for note in notes if note.get('source_file')]
            
            # Sort notes
            if sort_by == "Recent":
                notes = sorted(notes, key=lambda x: x['updated_at'], reverse=True)
            elif sort_by == "Oldest":
                notes = sorted(notes, key=lambda x: x['created_at'])
            elif sort_by == "Title A-Z":
                notes = sorted(notes, key=lambda x: x['title'].lower())
            elif sort_by == "Title Z-A":
                notes = sorted(notes, key=lambda x: x['title'].lower(), reverse=True)
            elif sort_by == "Priority":
                priority_order = {'high': 3, 'medium': 2, 'low': 1}
                notes = sorted(notes, key=lambda x: priority_order.get(x['priority'], 0), reverse=True)
            
            if notes:
                st.markdown(f"### 📋 Found {len(notes)} note(s)")
                
                # Display notes
                for note in notes:
                    with st.expander(f"{'⭐' if note['is_favorite'] else '📝'} {note['title']}"):
                        # Note metadata
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.markdown(f"**Category:** {note['category'].title()}")
                            st.markdown(f"**Priority:** {note['priority'].title()}")
                        with col2:
                            st.markdown(f"**Created:** {note['created_at'][:19]}")
                            st.markdown(f"**Updated:** {note['updated_at'][:19]}")
                        with col3:
                            if note.get('source_file'):
                                st.markdown(f"**Source:** {note['source_file']}")
                                if note.get('source_page'):
                                    st.markdown(f"**Page:** {note['source_page']}")
                        
                        # Tags
                        if note['tags']:
                            st.markdown(f"**Tags:** {', '.join(note['tags'])}")
                        
                        # Content
                        st.markdown("**Content:**")
                        st.markdown(note['content'])
                        
                        # Actions
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            if st.button(f"📝 Edit", key=f"edit_{note['id']}"):
                                # Store note for editing
                                st.session_state.editing_note = note
                                st.info("Note loaded for editing. Go to Create tab to modify.")
                        
                        with col2:
                            if st.button(f"📤 Export", key=f"export_{note['id']}"):
                                export_content = f"# {note['title']}\n\n"
                                export_content += f"**Category:** {note['category']}\n"
                                export_content += f"**Priority:** {note['priority']}\n"
                                export_content += f"**Tags:** {', '.join(note['tags'])}\n\n"
                                export_content += note['content']
                                
                                st.download_button(
                                    "Download Note",
                                    export_content,
                                    f"note_{note['title'].replace(' ', '_')}.md",
                                    "text/markdown",
                                    key=f"download_{note['id']}"
                                )
                        
                        with col3:
                            if st.button(f"🗑️ Delete", key=f"delete_{note['id']}"):
                                try:
                                    st.session_state.notes_manager.delete_note(note['id'])
                                    st.success("Note deleted successfully!")
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Error deleting note: {str(e)}")
            else:
                st.info("📝 No notes found matching your criteria.")
                
        except Exception as e:
            st.error(f"Error loading notes: {str(e)}")
    
    with tab4:
        st.markdown("### Search Notes")
        
        # Search input
        search_query = st.text_input(
            "Search in titles and content:",
            placeholder="Enter keywords to search..."
        )
        
        # Search options
        col1, col2 = st.columns(2)
        with col1:
            search_in_content = st.checkbox("Search in content", value=True)
            search_in_tags = st.checkbox("Search in tags", value=True)
        
        with col2:
            case_sensitive = st.checkbox("Case sensitive")
            exact_match = st.checkbox("Exact phrase match")
        
        if search_query:
            try:
                # Get all notes
                all_notes = st.session_state.notes_manager.get_notes()
                
                # Search logic
                matching_notes = []
                search_term = search_query if case_sensitive else search_query.lower()
                
                for note in all_notes:
                    match_found = False
                    
                    # Search in title
                    title_text = note['title'] if case_sensitive else note['title'].lower()
                    if exact_match:
                        if search_term in title_text:
                            match_found = True
                    else:
                        if any(term in title_text for term in search_term.split()):
                            match_found = True
                    
                    # Search in content
                    if search_in_content and not match_found:
                        content_text = note['content'] if case_sensitive else note['content'].lower()
                        if exact_match:
                            if search_term in content_text:
                                match_found = True
                        else:
                            if any(term in content_text for term in search_term.split()):
                                match_found = True
                    
                    # Search in tags
                    if search_in_tags and not match_found:
                        tags_text = ' '.join(note['tags']) if case_sensitive else ' '.join(note['tags']).lower()
                        if exact_match:
                            if search_term in tags_text:
                                match_found = True
                        else:
                            if any(term in tags_text for term in search_term.split()):
                                match_found = True
                    
                    if match_found:
                        matching_notes.append(note)
                
                if matching_notes:
                    st.success(f"🔍 Found {len(matching_notes)} matching note(s)")
                    
                    # Display results
                    for note in matching_notes:
                        with st.expander(f"{'⭐' if note['is_favorite'] else '📝'} {note['title']}"):
                            st.markdown(f"**Category:** {note['category'].title()}")
                            st.markdown(f"**Tags:** {', '.join(note['tags'])}")
                            st.markdown(f"**Content Preview:** {note['content'][:200]}...")
                            
                            if st.button(f"📖 View Full Note", key=f"view_{note['id']}"):
                                st.markdown("**Full Content:**")
                                st.markdown(note['content'])
                else:
                    st.info(f"🔍 No notes found matching '{search_query}'")
                    
            except Exception as e:
                st.error(f"Error searching notes: {str(e)}")
    
    with tab5:
        st.markdown("### Notes Analytics")
        
        try:
            # Get statistics
            stats = st.session_state.notes_manager.get_notes_statistics()
            
            # Overview metrics
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Notes", stats['total_notes'])
            with col2:
                st.metric("Favorite Notes", stats['favorite_notes'])
            with col3:
                st.metric("Total Tags", stats['total_tags'])
            with col4:
                st.metric("Avg. Note Length", f"{stats['average_note_length']:.0f} chars")
            
            # Recent notes metric
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Recent Notes (7 days)", stats['recent_notes'])
            
            # Tag usage
            if stats['top_tags']:
                st.markdown("### 🏷️ Most Used Tags")
                
                for tag, count in stats['top_tags'][:10]:  # Show top 10 tags
                    st.markdown(f"**{tag}:** {count} note(s)")
            
            # Recent activity
            recent_notes = st.session_state.notes_manager.get_all_notes(sort_by='updated_at', reverse=True)[:5]
            if recent_notes:
                st.markdown("### 📅 Recent Activity")
                for note in recent_notes:
                    st.markdown(f"• **{note['title']}** - {note['updated_at'][:19]}")
                    
        except Exception as e:
            st.error(f"Error loading analytics: {str(e)}")
    
    with tab6:
        st.markdown("### PDF Manager")
        st.markdown("Manage your saved PDF files and view storage statistics.")
        
        # Initialize PDF processor if not already done
        if 'pdf_processor' not in st.session_state:
            st.session_state.pdf_processor = PDFProcessor()
        
        # PDF Storage Statistics
        st.markdown("#### 📊 Storage Statistics")
        try:
            storage_stats = st.session_state.pdf_processor.get_pdf_storage_stats()
            
            if storage_stats:
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total PDFs", storage_stats['total_pdfs'])
                with col2:
                    st.metric("Storage Used", f"{storage_stats['total_size_mb']:.1f} MB")
                with col3:
                    st.metric("Storage Directory", "📁")
                    st.caption(storage_stats['storage_directory'])
            else:
                st.info("No PDF storage statistics available.")
        except Exception as e:
            st.error(f"Error loading storage statistics: {str(e)}")
        
        st.markdown("---")
        
        # List Saved PDFs
        st.markdown("#### 📄 Saved PDFs")
        try:
            saved_pdfs = st.session_state.pdf_processor.list_saved_pdfs()
            
            if saved_pdfs:
                st.markdown(f"Found {len(saved_pdfs)} saved PDF(s):")
                
                for pdf_info in saved_pdfs:
                    with st.expander(f"📄 {pdf_info['original_name']}", expanded=False):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown(f"**Note ID:** {pdf_info['note_id']}")
                            st.markdown(f"**File Size:** {pdf_info['file_size'] / 1024:.1f} KB")
                            st.markdown(f"**File Hash:** {pdf_info['file_hash'][:16]}...")
                        
                        with col2:
                            import datetime
                            created_date = datetime.datetime.fromtimestamp(pdf_info['created_date'])
                            st.markdown(f"**Created:** {created_date.strftime('%Y-%m-%d %H:%M')}")
                            st.markdown(f"**Saved Path:** {pdf_info['saved_filename']}")
                        
                        # Action buttons
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            if st.button(f"🔗 View Note", key=f"view_note_{pdf_info['note_id']}"):
                                # Find and display the associated note
                                try:
                                    note = st.session_state.notes_manager.get_note(pdf_info['note_id'])
                                    if note:
                                        st.session_state.selected_note_id = pdf_info['note_id']
                                        st.success(f"Note found: {note['title']}")
                                    else:
                                        st.warning("Associated note not found.")
                                except Exception as e:
                                    st.error(f"Error finding note: {str(e)}")
                        
                        with col2:
                            if st.button(f"📁 Open File Location", key=f"open_loc_{pdf_info['note_id']}"):
                                st.info(f"File location: {pdf_info['saved_path']}")
                                st.caption("Copy this path to access the file directly.")
                            
                            # Add download button for PDF
                            try:
                                with open(pdf_info['saved_path'], 'rb') as pdf_file:
                                    pdf_bytes = pdf_file.read()
                                    st.download_button(
                                        label="⬇️ Download PDF",
                                        data=pdf_bytes,
                                        file_name=pdf_info['original_name'],
                                        mime="application/pdf",
                                        key=f"download_{pdf_info['note_id']}"
                                    )
                            except Exception as e:
                                st.caption(f"Download unavailable: {str(e)}")
                        
                        with col3:
                            if st.button(f"🗑️ Delete PDF", key=f"delete_pdf_{pdf_info['note_id']}", type="secondary"):
                                # Confirm deletion
                                if st.button(f"⚠️ Confirm Delete", key=f"confirm_delete_{pdf_info['note_id']}", type="primary"):
                                    try:
                                        success = st.session_state.pdf_processor.delete_saved_pdf(
                                            pdf_info['note_id'], 
                                            pdf_info['original_name']
                                        )
                                        if success:
                                            st.success(f"PDF {pdf_info['original_name']} deleted successfully!")
                                            st.rerun()
                                        else:
                                            st.error("Failed to delete PDF file.")
                                    except Exception as e:
                                        st.error(f"Error deleting PDF: {str(e)}")
            else:
                st.info("No saved PDFs found. Upload PDFs through the 'PDF Upload' tab to see them here.")
        except Exception as e:
            st.error(f"Error loading saved PDFs: {str(e)}")
                
        # Quick Upload Section
        st.markdown("---")
        st.markdown("#### ⚡ Quick PDF Upload")
        st.markdown("Upload a PDF directly from the PDF Manager:")
        
        quick_upload_file = st.file_uploader(
            "Choose any file", 
            key="quick_file_upload",
            help="Upload any file format to extract text and create notes - PDFs, Word docs, images, spreadsheets, presentations, and more!"
        )
        
        if quick_upload_file is not None:
            if st.button("🚀 Process PDF", key="quick_process_pdf"):
                try:
                    # Extract text directly from uploaded file
                    extracted_text = st.session_state.file_processor.extract_text_from_uploaded_file(quick_upload_file)
                    
                    if extracted_text:
                        # Create note from extracted text
                        note_title = f"Notes from {quick_upload_file.name}"
                        
                        # Create the note
                        note_id = st.session_state.notes_manager.create_note(
                            title=note_title,
                            content=extracted_text,
                            tags=["pdf", "extracted", "quick-upload"],
                            category="reading",
                            priority="medium",
                            is_favorite=False,
                            source_file=quick_upload_file.name
                        )
                        
                        if note_id:
                            # Save PDF for future retrieval
                            try:
                                quick_upload_file.seek(0)  # Reset file pointer
                                pdf_info = st.session_state.pdf_processor.save_pdf_for_future_retrieval(
                                    quick_upload_file, note_id
                                )
                                st.success(f"✅ Note created successfully from {quick_upload_file.name}!")
                                st.info(f"📁 PDF saved for future reference: {pdf_info['saved_filename']}")
                                st.rerun()  # Refresh to show the new PDF in the list
                            except Exception as e:
                                st.success(f"✅ Note created successfully from {quick_upload_file.name}!")
                                st.warning(f"⚠️ Note created but PDF saving failed: {str(e)}")
                        else:
                            st.error("Failed to create note from PDF.")
                    else:
                        st.error(f"Could not extract text from {quick_upload_file.name}. Please ensure it's a valid PDF with readable text.")
                        
                except Exception as e:
                    st.error(f"Error processing {quick_upload_file.name}: {str(e)}")
        
        # PDF Viewer Section
        if saved_pdfs:
            st.markdown("---")
            st.markdown("#### 👁️ PDF Viewer")
            
            # Select PDF to view
            pdf_options = {f"{pdf['original_name']} (Note: {pdf['note_id']})": pdf for pdf in saved_pdfs}
            selected_pdf_name = st.selectbox(
                "Select a PDF to view:",
                options=list(pdf_options.keys()),
                key="pdf_viewer_select"
            )
            
            if selected_pdf_name:
                selected_pdf = pdf_options[selected_pdf_name]
                
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    try:
                        # Display PDF using iframe (if accessible via web)
                        with open(selected_pdf['saved_path'], 'rb') as pdf_file:
                            pdf_bytes = pdf_file.read()
                            
                        # Create a base64 encoded version for display
                        import base64
                        base64_pdf = base64.b64encode(pdf_bytes).decode('utf-8')
                        
                        # Display PDF in iframe
                        pdf_display = f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="100%" height="600" type="application/pdf"></iframe>'
                        st.markdown(pdf_display, unsafe_allow_html=True)
                        
                    except Exception as e:
                        st.error(f"Cannot display PDF: {str(e)}")
                        st.info("Use the download button to view the PDF in your default PDF viewer.")
                
                with col2:
                    st.markdown("**PDF Information:**")
                    st.markdown(f"📄 **Name:** {selected_pdf['original_name']}")
                    st.markdown(f"📝 **Note ID:** {selected_pdf['note_id']}")
                    st.markdown(f"📊 **Size:** {selected_pdf['file_size'] / 1024:.1f} KB")
                    
                    # Quick actions for selected PDF
                    if st.button("🔗 Go to Note", key="goto_note_from_viewer"):
                        st.session_state.selected_note_id = selected_pdf['note_id']
                        st.success("Note selected! Switch to Browse tab to view.")
                    
                    # Download button
                    try:
                        with open(selected_pdf['saved_path'], 'rb') as pdf_file:
                            pdf_bytes = pdf_file.read()
                            st.download_button(
                                label="⬇️ Download PDF",
                                data=pdf_bytes,
                                file_name=selected_pdf['original_name'],
                                mime="application/pdf",
                                key="viewer_download"
                            )
                    except Exception as e:
                        st.error(f"Download error: {str(e)}")
        
        # Cleanup options
        st.markdown("---")
        st.markdown("#### 🧹 Cleanup Options")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 Refresh PDF List", type="secondary"):
                st.rerun()
        
        with col2:
            if st.button("⚠️ Clear All PDFs", type="secondary"):
                st.warning("This will delete ALL saved PDF files. This action cannot be undone!")
                if st.button("🗑️ Confirm Clear All", type="primary"):
                    try:
                        saved_pdfs = st.session_state.pdf_processor.list_saved_pdfs()
                        deleted_count = 0
                        for pdf_info in saved_pdfs:
                            success = st.session_state.pdf_processor.delete_saved_pdf(
                                pdf_info['note_id'], 
                                pdf_info['original_name']
                            )
                            if success:
                                deleted_count += 1
                        
                        st.success(f"Deleted {deleted_count} PDF files successfully!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error during cleanup: {str(e)}")

def show_chatbot_interface():
    """AI Chatbot interface powered by IBM Granite"""
    st.title("🤖 AI Academic Assistant")
    st.markdown("**Powered by GPT-2** - Your intelligent study companion for document-based Q&A with support for any file format")
    
    # Initialize chatbot engine
    if 'chatbot_engine' not in st.session_state:
        st.session_state.chatbot_engine = ChatbotEngine()
    
    # Initialize chat history
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    # Initialize selected domain
    if 'selected_domain' not in st.session_state:
        st.session_state.selected_domain = None
    
    # Validate setup
    is_valid, status_message = st.session_state.chatbot_engine.validate_setup()
    
    if not is_valid:
        st.error(status_message)
        st.info("💡 **Setup Instructions:**")
        st.markdown("""
        1. Get your Hugging Face API token from [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
        2. Add it to your `.env` file as `HUGGINGFACE_API_TOKEN=your_token_here`
        3. Restart the application
        """)
        return
    
    # Show status
    if "loading" in status_message.lower():
        st.warning(status_message)
    else:
        st.success(status_message)
    
    # Domain selection
    st.markdown("### 🎓 Select Your Academic Domain")
    domains = st.session_state.chatbot_engine.get_domains()
    
    selected_domain = st.selectbox(
        "Choose your class/branch/subject:",
        domains,
        index=domains.index(st.session_state.selected_domain) if st.session_state.selected_domain in domains else 0,
        help="This helps the AI tailor responses to your specific field of study"
    )
    
    if selected_domain != st.session_state.selected_domain:
        st.session_state.selected_domain = selected_domain
        st.rerun()
    
    # File content extraction
    file_content = ""
    if st.session_state.uploaded_files:
        st.markdown("### 📄 Uploaded Documents")
        st.info(f"✅ {len(st.session_state.uploaded_files)} file(s) loaded and ready for Q&A")
        
        # Extract content from uploaded files
        with st.spinner("Processing file content..."):
            file_content = st.session_state.chatbot_engine.extract_file_content(st.session_state.uploaded_files)
        
        if file_content:
            with st.expander("📖 View File Content Summary"):
                st.text_area(
                    "Extracted Content (first 1000 characters):",
                    file_content[:1000] + "..." if len(file_content) > 1000 else file_content,
                    height=200,
                    disabled=True
                )
    else:
        st.warning("📁 No files uploaded. Upload any file format in the sidebar to enable document-based Q&A.")
    
    # Chat interface
    st.markdown("### 💬 Chat with AI Assistant")
    
    # Display chat history
    if st.session_state.chat_history:
        st.markdown("#### Previous Conversations")
        for i, exchange in enumerate(st.session_state.chat_history):
            with st.container():
                # User message
                st.markdown(f"**👤 You:** {exchange['user']}")
                # Assistant response
                st.markdown(f"**🤖 Assistant:** {exchange['assistant']}")
                
                # Add TTS button for each assistant response
                col_tts, col_spacer = st.columns([1, 4])
                with col_tts:
                    if st.button(f"🔊 Listen", key=f"tts_btn_{i}", help="Listen to this response"):
                        with st.spinner("Generating speech..."):
                            try:
                                # Initialize TTS engine if not already done
                                if 'tts_engine' not in st.session_state:
                                    from src.tts_engine import TTSEngine
                                    st.session_state.tts_engine = TTSEngine()
                                
                                # Generate speech for the assistant response
                                tts_result = st.session_state.tts_engine.synthesize_speech(
                                    exchange['assistant'], 
                                    language="en", 
                                    speed=1.0
                                )
                                
                                if tts_result:
                                    if tts_result.get('use_browser_tts', False):
                                        # Use browser-based TTS as fallback
                                        browser_tts_html = f"""
                                        <script>
                                            function speakText_{i}() {{
                                                if ('speechSynthesis' in window) {{
                                                    const utterance = new SpeechSynthesisUtterance(`{tts_result['text'].replace('`', '\\`')}`);
                                                    utterance.lang = '{tts_result['language']}';
                                                    utterance.rate = {tts_result['speed']};
                                                    speechSynthesis.speak(utterance);
                                                }} else {{
                                                    alert('Speech synthesis not supported in this browser.');
                                                }}
                                            }}
                                            speakText_{i}();
                                        </script>
                                        <div style="padding: 5px; background-color: #f0f2f6; border-radius: 3px; margin: 5px 0; font-size: 12px;">
                                            <p>🔊 Playing audio...</p>
                                        </div>
                                        """
                                        st.components.v1.html(browser_tts_html, height=50)
                                    elif 'audio_base64' in tts_result and tts_result['audio_base64']:
                                        # Display audio player for server-generated audio
                                        audio_html = f"""
                                        <audio controls autoplay style="width: 100%; height: 40px;">
                                            <source src="data:audio/wav;base64,{tts_result['audio_base64']}" type="audio/wav">
                                            Your browser does not support the audio element.
                                        </audio>
                                        """
                                        st.components.v1.html(audio_html, height=50)
                                else:
                                    st.error("Failed to generate speech. Please try again.")
                            except Exception as e:
                                st.error(f"TTS Error: {str(e)}")
                
                st.markdown("---")
    
    # Chat input
    with st.form("chat_form", clear_on_submit=True):
        user_question = st.text_area(
            "Ask a question about your uploaded files or general academic topics:",
            placeholder="e.g., 'Explain the concept of neural networks from my uploaded notes' or 'What is machine learning?'",
            height=100
        )
        
        # TTS Settings
        with st.expander("🔊 Text-to-Speech Settings"):
            col_tts1, col_tts2 = st.columns(2)
            with col_tts1:
                enable_auto_tts = st.checkbox("Auto-play responses", value=False, help="Automatically play TTS for new responses")
            with col_tts2:
                tts_speed = st.slider("Speech Speed", 0.5, 2.0, 1.0, 0.1, help="Adjust the speed of speech synthesis")
        
        col1, col2, col3 = st.columns([1, 1, 2])
        
        with col1:
            submit_button = st.form_submit_button("💬 Send", use_container_width=True)
        
        with col2:
            clear_button = st.form_submit_button("🗑️ Clear Chat", use_container_width=True)
    
    # Handle form submissions
    if clear_button:
        st.session_state.chat_history = []
        st.rerun()
    
    if submit_button and user_question.strip():
        if not st.session_state.selected_domain:
            st.error("Please select your academic domain first.")
        else:
            with st.spinner("🤔 Thinking..."):
                # Generate response
                response = st.session_state.chatbot_engine.generate_response(
                    user_question,
                    file_content,
                    st.session_state.selected_domain,
                    st.session_state.chat_history
                )
                
                # Add to chat history
                st.session_state.chat_history.append({
                    'user': user_question,
                    'assistant': response
                })
                
                # Auto-TTS for new response if enabled
                if enable_auto_tts:
                    with st.spinner("Generating speech..."):
                        try:
                            # Initialize TTS engine if not already done
                            if 'tts_engine' not in st.session_state:
                                from src.tts_engine import TTSEngine
                                st.session_state.tts_engine = TTSEngine()
                            
                            # Generate speech for the new response
                            tts_result = st.session_state.tts_engine.synthesize_speech(
                                response, 
                                language="en", 
                                speed=tts_speed
                            )
                            
                            if tts_result:
                                if tts_result.get('use_browser_tts', False):
                                    # Use browser-based TTS as fallback
                                    browser_tts_html = f"""
                                    <script>
                                        function speakNewResponse() {{
                                            if ('speechSynthesis' in window) {{
                                                const utterance = new SpeechSynthesisUtterance(`{tts_result['text'].replace('`', '\\`')}`);
                                                utterance.lang = '{tts_result['language']}';
                                                utterance.rate = {tts_result['speed']};
                                                speechSynthesis.speak(utterance);
                                            }} else {{
                                                alert('Speech synthesis not supported in this browser.');
                                            }}
                                        }}
                                        speakNewResponse();
                                    </script>
                                    <div style="padding: 10px; background-color: #e8f5e8; border-radius: 5px; margin: 10px 0; border-left: 4px solid #4CAF50;">
                                        <p>🔊 Auto-playing response...</p>
                                    </div>
                                    """
                                    st.components.v1.html(browser_tts_html, height=80)
                                elif 'audio_base64' in tts_result and tts_result['audio_base64']:
                                    # Display audio player for server-generated audio
                                    st.success("🔊 Auto-playing response:")
                                    audio_html = f"""
                                    <audio controls autoplay style="width: 100%; height: 50px;">
                                        <source src="data:audio/wav;base64,{tts_result['audio_base64']}" type="audio/wav">
                                        Your browser does not support the audio element.
                                    </audio>
                                    """
                                    st.components.v1.html(audio_html, height=60)
                            else:
                                st.warning("Could not generate speech for the response.")
                        except Exception as e:
                            st.error(f"TTS Error: {str(e)}")
                
                # Limit chat history to last 10 exchanges
                if len(st.session_state.chat_history) > 10:
                    st.session_state.chat_history = st.session_state.chat_history[-10:]
                
                st.rerun()
    
    # Usage tips
    with st.expander("💡 Usage Tips"):
        st.markdown("""
        **How to get the best results:**
        
        1. **Upload relevant PDFs** - The AI works best when it has your study materials to reference
        2. **Be specific** - Ask detailed questions about concepts, formulas, or topics
        3. **Choose the right domain** - Select your academic field for tailored responses
        4. **Ask follow-up questions** - Build on previous answers for deeper understanding
        5. **Use Text-to-Speech** - Enable auto-play or click 🔊 Listen buttons to hear responses
        
        **Example questions:**
        - "Explain the backpropagation algorithm from my neural networks notes"
        - "What are the key differences between supervised and unsupervised learning?"
        - "Summarize the main points from chapter 3 of my uploaded textbook"
        - "Give me practice problems related to this topic"
        
        **Text-to-Speech Features:**
        - 🔊 **Listen buttons** - Click to hear any previous response
        - 🎵 **Auto-play** - Enable to automatically play new responses
        - ⚡ **Speed control** - Adjust speech speed from 0.5x to 2.0x
        - 🌐 **Multiple engines** - Uses gTTS, Hugging Face API, or browser TTS as fallback
        """)
    
    # Model information
    with st.expander("ℹ️ About the AI Model"):
        st.markdown("""
        **IBM Granite 3.3-2B Instruct**
        
        This chatbot is powered by IBM's Granite model, specifically designed for:
        - 📚 Academic assistance and tutoring
        - 📄 Document-based question answering
        - 🎯 Domain-specific knowledge
        - 💡 Clear, educational explanations
        
        The model prioritizes accuracy and educational value, making it ideal for students and learners.
        """)


if __name__ == "__main__":
    main()