#!/usr/bin/env python3
"""
Script to help set up Hugging Face API token for enhanced TTS functionality.

This script will guide you through setting up your Hugging Face API token
so the application can use high-quality TTS models via the Hugging Face API.
"""

import os
import sys

def setup_hf_token():
    """Guide user through setting up Hugging Face API token."""
    print("🤗 Hugging Face API Token Setup")
    print("=" * 40)
    print()
    print("This script will help you set up your Hugging Face API token for")
    print("enhanced text-to-speech functionality.")
    print()
    print("Benefits of using Hugging Face API:")
    print("✅ Higher quality speech synthesis")
    print("✅ Multiple TTS model options")
    print("✅ No local model downloads required")
    print("✅ Faster processing")
    print()
    
    # Check if token already exists
    existing_token = os.getenv('HUGGINGFACE_API_TOKEN')
    if existing_token:
        print(f"✅ Hugging Face API token is already set!")
        print(f"Token preview: {existing_token[:8]}...{existing_token[-4:]}")
        print()
        update = input("Do you want to update the token? (y/N): ").lower().strip()
        if update != 'y':
            print("Token setup skipped.")
            return
    
    print("To get your Hugging Face API token:")
    print("1. Go to https://huggingface.co/settings/tokens")
    print("2. Create a new token with 'Read' permissions")
    print("3. Copy the token")
    print()
    
    token = input("Enter your Hugging Face API token: ").strip()
    
    if not token:
        print("❌ No token provided. Setup cancelled.")
        return
    
    if len(token) < 20:
        print("⚠️  Warning: Token seems too short. Please verify it's correct.")
    
    # Method 1: Set for current session
    os.environ['HUGGINGFACE_API_TOKEN'] = token
    print("✅ Token set for current session.")
    
    # Method 2: Create .env file
    env_file = '.env'
    try:
        # Read existing .env file
        env_content = []
        if os.path.exists(env_file):
            with open(env_file, 'r') as f:
                env_content = f.readlines()
        
        # Remove existing HUGGINGFACE_API_TOKEN lines
        env_content = [line for line in env_content if not line.startswith('HUGGINGFACE_API_TOKEN=')]
        
        # Add new token
        env_content.append(f'HUGGINGFACE_API_TOKEN={token}\n')
        
        # Write back to .env file
        with open(env_file, 'w') as f:
            f.writelines(env_content)
        
        print(f"✅ Token saved to {env_file} file.")
        
    except Exception as e:
        print(f"⚠️  Could not save to .env file: {e}")
    
    # Method 3: Instructions for permanent setup
    print()
    print("For permanent setup across all sessions:")
    print()
    print("Windows (Command Prompt):")
    print(f'setx HUGGINGFACE_API_TOKEN "{token}"')
    print()
    print("Windows (PowerShell):")
    print(f'[Environment]::SetEnvironmentVariable("HUGGINGFACE_API_TOKEN", "{token}", "User")')
    print()
    print("Linux/Mac:")
    print(f'export HUGGINGFACE_API_TOKEN="{token}"')
    print("# Add the above line to your ~/.bashrc or ~/.zshrc file")
    print()
    
    print("🎉 Setup complete! Your TTS engine will now use high-quality Hugging Face models.")
    print()
    print("Note: You may need to restart your application for the changes to take effect.")

def test_token():
    """Test if the Hugging Face token is working."""
    token = os.getenv('HUGGINGFACE_API_TOKEN')
    
    if not token:
        print("❌ No Hugging Face API token found.")
        print("Run this script to set up your token.")
        return False
    
    print("🧪 Testing Hugging Face API token...")
    
    try:
        import requests
        
        # Test API access with a simple request
        headers = {
            "Authorization": f"Bearer {token}"
        }
        
        response = requests.get(
            "https://api-inference.huggingface.co/models/microsoft/speecht5_tts",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            print("✅ Token is valid and API is accessible!")
            return True
        elif response.status_code == 401:
            print("❌ Token is invalid or expired.")
            return False
        else:
            print(f"⚠️  API returned status code: {response.status_code}")
            print("This might be temporary. Try again later.")
            return False
            
    except ImportError:
        print("⚠️  'requests' library not found. Install it with: pip install requests")
        return False
    except Exception as e:
        print(f"❌ Error testing token: {e}")
        return False

def main():
    """Main function."""
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        test_token()
    else:
        setup_hf_token()
        print()
        test_token()

if __name__ == "__main__":
    main()