import requests
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
api_token = os.getenv('HUGGINGFACE_API_TOKEN')
model_name = "ibm-granite/granite-3.3-2b-instruct"
api_url = f"https://api-inference.huggingface.co/models/{model_name}"

headers = {
    "Authorization": f"Bearer {api_token}",
    "Content-Type": "application/json"
}

def test_granite_api():
    """Test the IBM Granite model via Hugging Face API"""
    
    print(f"Testing IBM Granite 3.3 2B Instruct model: {model_name}")
    print(f"API URL: {api_url}")
    print("-" * 50)
    
    # Test prompt
    prompt = "What are the key benefits of renewable energy sources?"
    
    # Prepare the payload
    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": 200,
            "temperature": 0.7,
            "do_sample": True,
            "return_full_text": False
        }
    }
    
    try:
        print(f"Sending request to API...")
        response = requests.post(api_url, headers=headers, json=payload, timeout=30)
        
        print(f"Response Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("\n✅ SUCCESS! Model is working correctly.")
            print("\nPrompt:")
            print(prompt)
            print("\nResponse:")
            if isinstance(result, list) and len(result) > 0:
                print(result[0].get('generated_text', 'No text generated'))
            else:
                print(result)
        elif response.status_code == 503:
            print("\n⏳ Model is loading. Please wait a few minutes and try again.")
            print("Response:", response.text)
        elif response.status_code == 404:
            print("\n❌ Model not found. Please check the model name.")
            print("Response:", response.text)
        elif response.status_code == 401:
            print("\n❌ Authentication failed. Please check your API token.")
            print("Response:", response.text)
        else:
            print(f"\n❌ Request failed with status code: {response.status_code}")
            print("Response:", response.text)
            
    except requests.exceptions.Timeout:
        print("\n⏰ Request timed out. The model might be loading.")
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Request failed: {str(e)}")
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")

if __name__ == "__main__":
    if not api_token:
        print("❌ HUGGINGFACE_API_TOKEN not found in environment variables.")
        print("Please make sure your .env file contains:")
        print("HUGGINGFACE_API_TOKEN=your_token_here")
    else:
        print(f"✅ API Token found: {api_token[:10]}...")
        test_granite_api()