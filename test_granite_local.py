from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
import torch

# Check if CUDA is available
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Using device: {device}")

model_path = "ibm-granite/granite-3.3-2b-instruct"

print("Loading tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(model_path)

print("Loading model...")
# Use appropriate dtype based on device
if device == "cuda":
    model = AutoModelForCausalLM.from_pretrained(
        model_path,
        device_map=device,
        torch_dtype=torch.bfloat16,
    )
else:
    # For CPU, use float32
    model = AutoModelForCausalLM.from_pretrained(
        model_path,
        device_map=device,
        torch_dtype=torch.float32,
    )

print("Model loaded successfully!")

# Example conversation
conv = [{
    "role": "user", 
    "content": "Take a current environmental issue and work backward to devise an innovative prevention strategy that could have averted the problem."
}]

print("Generating response...")

# Apply chat template
input_ids = tokenizer.apply_chat_template(
    conv, 
    return_tensors="pt", 
    thinking=True, 
    return_dict=True, 
    add_generation_prompt=True
).to(device)

# Set seed for reproducibility
set_seed(42)

# Generate response
with torch.no_grad():
    output = model.generate(
        **input_ids,
        max_new_tokens=1024,  # Reduced for faster generation
        do_sample=True,
        temperature=0.7,
        pad_token_id=tokenizer.eos_token_id
    )

# Decode the response
prediction = tokenizer.decode(
    output[0, input_ids["input_ids"].shape[1]:], 
    skip_special_tokens=True
)

print("\n" + "="*50)
print("AI Response:")
print("="*50)
print(prediction)
print("="*50)