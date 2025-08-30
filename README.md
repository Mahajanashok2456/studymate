# StudyMate - AI Study Assistant 📚

StudyMate is a comprehensive AI-powered study assistant built with Streamlit that helps students organize, learn, and track their academic progress. The application supports multiple file formats and provides various study tools powered by simplified AI models.

## 🌟 Features

### 📁 Universal File Processing
- **Multi-format Support**: Upload and process PDFs, Word documents, PowerPoint presentations, Excel spreadsheets, images, code files, and more
- **Intelligent Text Extraction**: Advanced text extraction from various document types
- **OCR Support**: Extract text from images using Tesseract OCR

### 📊 Progress Tracker
- **Learning Analytics**: Track study sessions, time spent, and learning streaks
- **Performance Metrics**: Monitor quiz scores and overall academic progress
- **Goal Setting**: Set and track learning objectives
- **Activity Insights**: Analyze preferred study activities and patterns

### 📝 Notes Manager
- **Rich Note Creation**: Create and organize study notes with categories and tags
- **PDF Integration**: Upload and manage PDF documents with metadata
- **Advanced Search**: Search notes by content, tags, or categories
- **Export Options**: Export notes in JSON, TXT, or Markdown formats
- **Analytics Dashboard**: View note statistics and usage patterns

### 🤖 AI Summarizer
- **Document Summarization**: Generate concise summaries from uploaded documents
- **Extractive Summarization**: Key sentence extraction for quick understanding
- **Customizable Length**: Adjust summary length based on needs
- **Multi-format Support**: Summarize content from various file types

### 💬 AI Chatbot
- **Educational Assistant**: Get help with academic questions across multiple subjects
- **Subject Expertise**: Specialized knowledge in Math, Science, Literature, History, and more
- **Document-based Q&A**: Ask questions about uploaded documents
- **Conversational Interface**: Natural language interaction for learning support

### 🃏 Flashcards
- **AI-Generated Cards**: Automatically create flashcards from study materials
- **Multiple Card Types**: Question-answer, definition-term, concept-explanation formats
- **Study Sessions**: Interactive flashcard review with self-assessment
- **Progress Tracking**: Monitor flashcard performance and retention
- **Difficulty Levels**: Choose from easy, medium, or hard difficulty settings

### 📝 Quiz Generator
- **Automated Quiz Creation**: Generate quizzes from uploaded content
- **Multiple Choice Questions**: AI-powered MCQ generation with 4 options
- **Customizable Settings**: Adjust number of questions, difficulty, and time limits
- **Instant Feedback**: Get immediate results with explanations
- **Performance Analytics**: Track quiz scores and improvement over time

### 🎯 Mock Tests
- **Comprehensive Testing**: Create full-length practice tests
- **Timed Assessments**: Realistic exam conditions with time limits
- **Detailed Results**: In-depth analysis of test performance
- **Test Statistics**: Track attempts, average scores, and progress
- **Auto-submission**: Automatic test submission when time expires

### 🎨 Image Generator
- **AI-Powered Visuals**: Generate educational images and diagrams
- **Study Aid Creation**: Create visual learning materials
- **Customizable Output**: Adjust image dimensions and generation parameters
- **Educational Focus**: Optimized for academic and learning content

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup Instructions

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd studymatee
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Download required NLTK data** (first time only):
   ```python
   import nltk
   nltk.download('punkt')
   nltk.download('stopwords')
   nltk.download('wordnet')
   ```

4. **Install Tesseract OCR** (for image text extraction):
   - **Windows**: Download from [GitHub releases](https://github.com/UB-Mannheim/tesseract/wiki)
   - **macOS**: `brew install tesseract`
   - **Linux**: `sudo apt-get install tesseract-ocr`

5. **Configure IBM Granite Model** (recommended):
   ```bash
   # Create .env file for API tokens
   echo "HUGGINGFACE_API_TOKEN=your_token_here" > .env
   ```
   
   **Get your Hugging Face token**:
   - Visit [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
   - Create a new token with read permissions
   - Replace `your_token_here` with your actual token

6. **Create environment file** (optional):
   ```bash
   cp .env.example .env
   # Edit .env with additional configurations
   ```

## 🏃‍♂️ Running the Application

1. **Start the Streamlit server**:
   ```bash
   streamlit run app.py
   ```

2. **Access the application**:
   - Open your web browser
   - Navigate to `http://localhost:8501`
   - Start uploading documents and exploring features!

## 📁 Project Structure

```
studymatee/
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── .env                  # Environment variables (optional)
├── data/                 # Application data directory
│   ├── images/          # Generated images
│   ├── mock_tests/      # Saved mock tests
│   ├── notes/           # User notes and PDFs
│   ├── progress/        # Progress tracking data
│   ├── test_results/    # Quiz and test results
│   └── uploaded_files/  # Processed documents
├── src/                 # Source code modules
│   ├── ai_summarizer.py        # Document summarization
│   ├── chatbot_engine.py       # AI chatbot functionality
│   ├── file_processor.py       # Universal file processing
│   ├── flashcard_generator.py  # Flashcard creation
│   ├── image_generator.py      # AI image generation
│   ├── mock_test_generator.py  # Mock test creation
│   ├── notes_manager.py        # Notes management
│   ├── pdf_processor.py        # PDF processing
│   ├── progress_tracker.py     # Learning analytics
│   ├── quiz_generator.py       # Quiz creation
│   └── utils/                  # Utility modules
│       ├── config.py           # Configuration settings
│       └── helpers.py          # Helper functions
└── utils/               # Additional utilities
    ├── config.py        # Global configuration
    └── helpers.py       # Global helper functions
```

## 🔧 Configuration

### AI Model Integration

StudyMate now features **IBM Granite 3.3-2B Instruct** model integration for enhanced AI capabilities:

- **IBM Granite Model**: Advanced language model for chatbot, Q&A, and content generation
- **Hugging Face Integration**: Seamless API access to state-of-the-art models
- **Fallback Models**: Local rule-based systems ensure functionality without API access

### Environment Setup

To enable IBM Granite model features, configure your Hugging Face API token:

1. **Get your Hugging Face API token**:
   - Visit [Hugging Face Settings](https://huggingface.co/settings/tokens)
   - Create a new token with read permissions
   - Copy the generated token

2. **Configure the .env file**:
   ```bash
   # Create or edit .env file in the project root
   HUGGINGFACE_API_TOKEN=your_token_here
   ```

3. **Model Configuration**:
   - **Primary Model**: `ibm-granite/granite-3.3-2b-instruct`
   - **Backup Models**: Local rule-based systems
   - **Auto-fallback**: Switches to local models if API is unavailable

### Current Model Stack

- **Chatbot**: IBM Granite 3.3-2B Instruct (with rule-based fallback)
- **Summarization**: Extractive summarization using TF-IDF
- **Quiz Generation**: AI-powered with template-based fallback
- **Text-to-Speech**: Google Text-to-Speech (gTTS)
- **Image Generation**: Diffusers-based AI image generation

## 📚 Usage Guide

### Getting Started
1. **Upload Documents**: Use the sidebar to upload study materials in any supported format
2. **Choose a Feature**: Select from the navigation menu (Progress Tracker, Notes, AI Summarizer, etc.)
3. **Explore Tools**: Each feature has multiple tabs with different functionalities
4. **Track Progress**: Monitor your learning journey through the Progress Tracker

### Best Practices
- **Organize with Tags**: Use descriptive tags for notes and documents
- **Regular Reviews**: Use flashcards and quizzes for spaced repetition
- **Set Goals**: Define learning objectives in the Progress Tracker
- **Export Data**: Regularly backup your notes and progress data

## 🛠️ Supported File Formats

- **Documents**: PDF, DOCX, TXT, RTF
- **Presentations**: PPTX, PPT
- **Spreadsheets**: XLSX, XLS, CSV
- **Images**: PNG, JPG, JPEG, GIF, BMP
- **Code**: PY, JS, HTML, CSS, MD, and more
- **Archives**: ZIP (extracts and processes contents)

## 🔍 Troubleshooting

### Common Issues

1. **Tesseract not found**:
   - Ensure Tesseract OCR is installed and in your system PATH
   - On Windows, add Tesseract installation directory to PATH

2. **Module import errors**:
   - Verify all dependencies are installed: `pip install -r requirements.txt`
   - Check Python version compatibility (3.8+)

3. **File upload issues**:
   - Check file size limits (default: 10MB)
   - Ensure file format is supported
   - Verify file is not corrupted

4. **Performance issues**:
   - Close unused browser tabs
   - Restart the Streamlit server
   - Clear browser cache

### Getting Help

- Check the application logs for detailed error messages
- Ensure all required dependencies are properly installed
- Verify file permissions for the data directory

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues, feature requests, or pull requests.

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- **Streamlit**: For the amazing web app framework
- **IBM Granite**: For the powerful 3.3-2B Instruct language model
- **Hugging Face**: For providing seamless access to state-of-the-art AI models
- **Open Source Community**: For the various libraries and tools used

### About IBM Granite Model

The IBM Granite 3.3-2B Instruct model powers our advanced AI features:
- **Educational Focus**: Optimized for academic assistance and tutoring
- **Document Understanding**: Excellent performance on document-based Q&A
- **Multi-domain Knowledge**: Covers various academic subjects
- **Instruction Following**: Fine-tuned for clear, educational responses

## 📞 Support

For support, questions, or feedback:
- Create an issue in the repository
- Check the troubleshooting section above
- Review the documentation and code comments

---

**Happy Studying! 📚✨**

StudyMate is designed to make your learning journey more efficient, organized, and enjoyable. Whether you're preparing for exams, organizing research, or just trying to learn something new, StudyMate has the tools to help you succeed.
