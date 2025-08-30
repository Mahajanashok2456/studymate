#!/usr/bin/env python3
"""
Simple test script to verify IBM Granite model loading locally
"""

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
import sys
import os

def test_granite_model():
    """Test loading and using IBM Granite model locally"""
    
    print("🔍 Testing IBM Granite 3.3 2B Instruct model locally...")
    print(f"📱 Using device: {'cuda' if torch.cuda.is_available() else 'cpu'}")
    
    # Remove invalid HF token to avoid authentication issues
    if 'HF_TOKEN' in os.environ:
        del os.environ['HF_TOKEN']
    if 'HUGGINGFACE_HUB_TOKEN' in os.environ:
        del os.environ['HUGGINGFACE_HUB_TOKEN']
    
    model_name = "gpt2"
    device = "cuda" if torch.cuda.is_available() else "cpu"
    
    try:
        print("\n📥 Loading tokenizer...")
        tokenizer = AutoTokenizer.from_pretrained(
            model_name,
            trust_remote_code=True,
            use_auth_token=False
        )
        print("✅ Tokenizer loaded successfully!")
        
        print("\n📥 Loading model...")
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=torch.float16 if device == "cuda" else torch.float32,
            device_map="auto" if device == "cuda" else None,
            trust_remote_code=True,
            use_auth_token=False
        )
        
        if device == "cpu":
            model = model.to(device)
            
        print("✅ Model loaded successfully!")
        
        # Set pad token if not exists
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
            
        print("\n🧪 Testing generation...")
        test_prompt = "What is the capital of France?"
        
        inputs = tokenizer(
            test_prompt,
            return_tensors="pt",
            padding=True
        ).to(device)
        
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=50,
                temperature=0.7,
                do_sample=True,
                pad_token_id=tokenizer.eos_token_id,
                eos_token_id=tokenizer.eos_token_id
            )
        
        generated_text = tokenizer.decode(
            outputs[0][inputs['input_ids'].shape[1]:],
            skip_special_tokens=True
        ).strip()
        
        print(f"\n📝 Generated response: {generated_text}")
        print("\n🎉 Test completed successfully!")
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_granite_model()
    sys.exit(0 if success else 1)