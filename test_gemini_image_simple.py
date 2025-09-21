#!/usr/bin/env python3
from dotenv import load_dotenv
load_dotenv()

import os
import base64
import google.generativeai as genai
import PIL.Image

# Configure API
api_key = os.getenv('GEMINI_API_KEY')
if not api_key:
    print("No API key found")
    exit(1)

genai.configure(api_key=api_key)
model = genai.GenerativeModel('gemini-2.5-flash-image-preview')

print("Testing Gemini 2.5 Flash Image Preview...")

try:
    # Simple test
    response = model.generate_content(
        "Generate a simple red circle on white background",
        generation_config={
            "response_modalities": ["TEXT", "IMAGE"]
        }
    )
    
    print("Response received!")
    print(f"Candidates: {len(response.candidates) if response.candidates else 0}")
    
    if response.candidates and response.candidates[0].content.parts:
        for i, part in enumerate(response.candidates[0].content.parts):
            print(f"Part {i}: {type(part)}")
            if hasattr(part, 'text') and part.text:
                print(f"  Text: {part.text[:100]}...")
            if hasattr(part, 'inline_data') and part.inline_data:
                print(f"  Image data type: {type(part.inline_data.data)}")
                print(f"  Image data length: {len(part.inline_data.data)}")
                
                # Try to save
                try:
                    os.makedirs("test_images", exist_ok=True)
                    if isinstance(part.inline_data.data, bytes):
                        decoded_data = part.inline_data.data
                    else:
                        decoded_data = base64.b64decode(part.inline_data.data)
                    
                    with open("test_images/test.png", 'wb') as f:
                        f.write(decoded_data)
                    print(f"  Saved test image: {len(decoded_data)} bytes")
                except Exception as e:
                    print(f"  Save error: {e}")
    
except Exception as e:
    print(f"Error: {e}")
