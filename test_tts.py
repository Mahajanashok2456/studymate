#!/usr/bin/env python3
"""Test script for the new TTS functionality."""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from src.tts_engine import TTSEngine

def test_new_tts():
    """Test the new TTS functionality."""
    print("Testing New TTS Engine...")
    
    # Initialize TTS engine
    try:
        tts = TTSEngine()
        print(f"TTS Engine initialized successfully")
        print(f"API Token available: {bool(tts.hf_api_token)}")
        print(f"Is Available: {tts.is_available()}")
        
        # Test speech synthesis
        test_text = "Hello! This is a test of the improved text-to-speech functionality using gTTS and Hugging Face models."
        print(f"\nTesting with text: '{test_text}'")
        
        result = tts.synthesize_speech(test_text, language="en", speed=1.0)
        
        if result:
            print("\nTTS Result:")
            print(f"- Model used: {result.get('model_used', 'Unknown')}")
            print(f"- Use browser TTS: {result.get('use_browser_tts', False)}")
            print(f"- Has audio base64: {bool(result.get('audio_base64'))}")
            print(f"- Sample rate: {result.get('sample_rate', 'N/A')}")
            print(f"- Duration: {result.get('duration', 'N/A')} seconds")
            print(f"- Language: {result.get('language', 'N/A')}")
            
            if result.get('audio_base64'):
                print(f"- Audio base64 length: {len(result['audio_base64'])} characters")
                print("- Audio data successfully generated!")
            
            print("\n✅ New TTS test completed successfully!")
        else:
            print("\n❌ TTS test failed - no result returned")
            
    except Exception as e:
        print(f"\n❌ TTS test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_new_tts()