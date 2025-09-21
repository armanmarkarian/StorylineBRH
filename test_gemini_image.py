#!/usr/bin/env python3
"""
Simple test script to debug Gemini image generation
"""

import os
import base64
import google.generativeai as genai

def test_gemini_image():
    """Test Gemini image generation and see what we get back."""
    
    # Get API key from environment or use hardcoded
    api_key = os.getenv('GEMINI_API_KEY') or "AIzaSyCSZjntA4_4snEVv0CqvTdR9OoY5cMewJw"
    
    if not api_key:
        print("❌ No API key found")
        return
    
    # Configure Gemini
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.5-flash-image-preview')
    
    print("🧪 Testing Gemini image generation...")
    
    try:
        # Simple test prompt
        prompt = "Generate a simple red circle on white background, high quality"
        
        print(f"📝 Prompt: {prompt}")
        print("🔄 Making API call...")
        
        # Generate content
        response = model.generate_content(
            prompt,
            generation_config={
                "response_modalities": ["TEXT", "IMAGE"]
            }
        )
        
        print("✅ API call successful!")
        print(f"📊 Response type: {type(response)}")
        print(f"📊 Response attributes: {dir(response)}")
        
        if hasattr(response, 'candidates'):
            print(f"📊 Number of candidates: {len(response.candidates) if response.candidates else 0}")
            
            if response.candidates:
                candidate = response.candidates[0]
                print(f"📊 Candidate type: {type(candidate)}")
                print(f"📊 Candidate attributes: {dir(candidate)}")
                
                if hasattr(candidate, 'content'):
                    content = candidate.content
                    print(f"📊 Content type: {type(content)}")
                    print(f"📊 Content attributes: {dir(content)}")
                    
                    if hasattr(content, 'parts'):
                        parts = content.parts
                        print(f"📊 Number of parts: {len(parts) if parts else 0}")
                        
                        if parts:
                            for i, part in enumerate(parts):
                                print(f"\n🔍 Part {i}:")
                                print(f"   Type: {type(part)}")
                                print(f"   Attributes: {dir(part)}")
                                
                                if hasattr(part, 'inline_data'):
                                    inline_data = part.inline_data
                                    print(f"   Inline data: {inline_data}")
                                    if inline_data:
                                        print(f"   Data length: {len(inline_data.data) if inline_data.data else 0}")
                                        print(f"   MIME type: {inline_data.mime_type}")
                                        
                                        # Try to save the image
                                        if inline_data.data:
                                            try:
                                                decoded = base64.b64decode(inline_data.data)
                                                print(f"   Decoded size: {len(decoded)} bytes")
                                                
                                                # Check first few bytes
                                                print(f"   First 20 bytes: {decoded[:20]}")
                                                
                                                # Save to file
                                                with open('test_image.png', 'wb') as f:
                                                    f.write(decoded)
                                                print(f"   ✅ Saved test image to test_image.png")
                                                
                                            except Exception as e:
                                                print(f"   ❌ Error decoding/saving: {e}")
                                
                                elif hasattr(part, 'text'):
                                    print(f"   Text: {part.text[:200]}...")
                                else:
                                    print(f"   Unknown part type")
        else:
            print("❌ No candidates in response")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        print(f"Error type: {type(e)}")

if __name__ == "__main__":
    test_gemini_image()
