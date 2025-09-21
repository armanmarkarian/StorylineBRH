#!/usr/bin/env python3
"""
Simple Gemini Storyboard Generator
Uses Gemini for prompt expansion and Gemini 2.5 Flash Image Preview for image generation
Supports reference images for character and environment consistency
"""

from dotenv import load_dotenv
load_dotenv()

import os
import json
import base64
import time
from typing import List, Dict, Optional
import google.generativeai as genai

class StoryboardGenerator:
    def __init__(self, api_key: str):
        """Initialize with Gemini API key."""
        genai.configure(api_key=api_key)
        self.text_model = genai.GenerativeModel('gemini-1.5-flash')
        self.image_model = genai.GenerativeModel('gemini-2.5-flash-image-preview')
        
    def create_storyboard(self, user_prompt: str, num_panels: int = 4, 
                         reference_images: List[str] = None) -> Dict:
        """Create a complete storyboard with text and images."""
        
        print(f"🎬 Creating {num_panels}-panel storyboard for: {user_prompt}")
        
        if reference_images:
            print(f"📁 Using {len(reference_images)} reference images")
        
        # Step 1: Expand prompt with Gemini
        print("🧠 Step 1: Expanding prompt with Gemini...")
        panels = self._expand_prompt(user_prompt, num_panels, reference_images)
        
        # Step 2: Generate images with Gemini 2.5 Flash Image Preview
        print("🎨 Step 2: Generating images with Gemini 2.5 Flash Image Preview...")
        images = self._generate_images(panels, reference_images)
        
        return {
            "prompt": user_prompt,
            "panels": panels,
            "images": images,
            "reference_images": reference_images or []
        }
    
    def _expand_prompt(self, user_prompt: str, num_panels: int, 
                      reference_images: List[str] = None) -> List[Dict]:
        """Expand user prompt into detailed storyboard panels."""
        
        # Build system prompt with reference image context
        reference_context = ""
        if reference_images:
            reference_context = f"\n\nReference images provided: {', '.join([os.path.basename(img) for img in reference_images])}"
            reference_context += "\nUse these reference images to maintain visual consistency in character design and environment style."
        
        system_prompt = f"""You are a professional storyboard artist. Create a {num_panels}-panel storyboard for this prompt: "{user_prompt}"{reference_context}

For each panel, provide:
- shot_type: (Wide Shot, Medium Shot, Close-up, etc.)
- camera_angle: (High angle, Low angle, Eye-level, etc.)
- description: (Detailed visual description for image generation, referencing the provided images for consistency)

Return as JSON array with {num_panels} panels."""

        try:
            response = self.text_model.generate_content(system_prompt)
            panels_text = response.text.strip()
            
            # Extract JSON from response
            if "```json" in panels_text:
                panels_text = panels_text.split("```json")[1].split("```")[0]
            elif "```" in panels_text:
                panels_text = panels_text.split("```")[1].split("```")[0]
            
            panels = json.loads(panels_text)
            print(f"  ✅ Generated {len(panels)} storyboard panels")
            return panels
            
        except Exception as e:
            print(f"  ❌ Error expanding prompt: {e}")
            return self._create_fallback_panels(user_prompt, num_panels)
    
    def _generate_images(self, panels: List[Dict], reference_images: List[str] = None) -> List[str]:
        """Generate images for each panel."""
        
        print(f"  🎨 Generating {len(panels)} images...")
        images = []
        
        for i, panel in enumerate(panels):
            print(f"  🎨 Generating image {i+1}/{len(panels)}...")
            
            try:
                # Create prompt
                prompt = f"{panel['description']}, {panel['shot_type']}, {panel['camera_angle']}, high quality, detailed, cinematic"
                
                # Prepare content
                content_parts = [prompt]
                
                # Add reference images
                if reference_images:
                    for ref_img in reference_images:
                        if os.path.exists(ref_img):
                            with open(ref_img, 'rb') as f:
                                image_data = base64.b64encode(f.read()).decode()
                                content_parts.append({
                                    "mime_type": "image/png",
                                    "data": image_data
                                })
                
                # Generate image
                response = self.image_model.generate_content(
                    content_parts,
                    generation_config={
                        "response_modalities": ["IMAGE"]
                    }
                )
                
                # Debug: Check response structure
                print(f"    🔍 Response type: {type(response)}")
                print(f"    🔍 Has candidates: {hasattr(response, 'candidates')}")
                if hasattr(response, 'candidates') and response.candidates:
                    print(f"    🔍 Number of candidates: {len(response.candidates)}")
                    print(f"    🔍 First candidate type: {type(response.candidates[0])}")
                    if hasattr(response.candidates[0], 'content'):
                        print(f"    🔍 Content type: {type(response.candidates[0].content)}")
                        if hasattr(response.candidates[0].content, 'parts'):
                            print(f"    🔍 Number of parts: {len(response.candidates[0].content.parts)}")
                            for j, part in enumerate(response.candidates[0].content.parts):
                                print(f"    🔍 Part {j}: {type(part)}")
                                print(f"    🔍 Part {j} attributes: {[attr for attr in dir(part) if not attr.startswith('_')]}")
                                if hasattr(part, 'inline_data'):
                                    print(f"    🔍 Part {j} has inline_data: {part.inline_data is not None}")
                                    if part.inline_data:
                                        print(f"    🔍 Part {j} inline_data type: {type(part.inline_data)}")
                                        print(f"    🔍 Part {j} inline_data attributes: {[attr for attr in dir(part.inline_data) if not attr.startswith('_')]}")
                
                # Extract and save image
                if response.candidates and response.candidates[0].content.parts:
                    for part in response.candidates[0].content.parts:
                        if hasattr(part, 'inline_data') and part.inline_data:
                            print(f"    🔍 Found inline_data, MIME type: {getattr(part.inline_data, 'mime_type', 'unknown')}")
                            
                            # Try different ways to access the data
                            try:
                                # Method 1: Direct access
                                image_data = part.inline_data.data
                                print(f"    🔍 Method 1 - Direct access: {len(image_data)} chars")
                            except:
                                try:
                                    # Method 2: Get as bytes
                                    image_data = part.inline_data.data.encode('utf-8')
                                    print(f"    🔍 Method 2 - As bytes: {len(image_data)} bytes")
                                except:
                                    # Method 3: Try different attribute
                                    image_data = getattr(part.inline_data, 'data', None)
                                    print(f"    🔍 Method 3 - Getattr: {len(image_data) if image_data else 'None'}")
                            
                            if image_data:
                                image_path = self._save_image(image_data, f"panel_{i+1}")
                                if image_path:
                                    images.append(image_path)
                                    print(f"    ✅ Saved: {image_path}")
                                    break
                    else:
                        images.append(None)
                        print(f"    ❌ No image in response")
                else:
                    images.append(None)
                    print(f"    ❌ No response")
                    
            except Exception as e:
                print(f"    ❌ Error: {e}")
                images.append(None)
            
            # Wait between requests
            if i < len(panels) - 1:
                time.sleep(2)
        
        return images
    
    def _save_image(self, image_data: str, filename: str) -> str:
        """Save base64 image data to file."""
        
        try:
            # Create output directory
            os.makedirs("storyboard_images", exist_ok=True)
            
            # Debug: Check the image data
            print(f"    🔍 Image data length: {len(image_data)} characters")
            
            # The issue is that the base64 data might be corrupted or truncated
            # Let's try to handle this more carefully
            
            # Clean the base64 data - remove any whitespace or newlines
            clean_data = image_data.strip().replace('\n', '').replace('\r', '').replace(' ', '')
            print(f"    🔍 Cleaned data length: {len(clean_data)} characters")
            
            # Try to decode with padding if needed
            try:
                # Add padding if needed
                missing_padding = len(clean_data) % 4
                if missing_padding:
                    clean_data += '=' * (4 - missing_padding)
                
                decoded_data = base64.b64decode(clean_data)
                print(f"    🔍 Decoded size: {len(decoded_data)} bytes")
                
                # Check if it looks like a valid image
                if len(decoded_data) < 1000:  # Increased threshold
                    print(f"    ⚠️ Image data is too small: {len(decoded_data)} bytes")
                    return None
                
                # Check for valid image headers
                if decoded_data.startswith(b'\x89PNG'):
                    print(f"    📊 Detected PNG format")
                    file_path = f"storyboard_images/{filename}.png"
                elif decoded_data.startswith(b'\xff\xd8\xff'):
                    print(f"    📊 Detected JPEG format")
                    file_path = f"storyboard_images/{filename}.jpg"
                else:
                    print(f"    ⚠️ Unknown format, saving as PNG")
                    file_path = f"storyboard_images/{filename}.png"
                
                with open(file_path, 'wb') as f:
                    f.write(decoded_data)
                
                # Verify file was created
                if os.path.exists(file_path):
                    file_size = os.path.getsize(file_path)
                    print(f"    ✅ Saved: {file_path} ({file_size} bytes)")
                    return file_path
                else:
                    print(f"    ❌ File was not created")
                    return None
                    
            except Exception as decode_error:
                print(f"    ❌ Base64 decode error: {decode_error}")
                return None
            
        except Exception as e:
            print(f"    ❌ Save error: {e}")
            return None
    
    def _create_fallback_panels(self, user_prompt: str, num_panels: int) -> List[Dict]:
        """Create fallback panels if JSON parsing fails."""
        
        panels = []
        for i in range(num_panels):
            panels.append({
                "shot_type": "Medium Shot",
                "camera_angle": "Eye-level",
                "description": f"Panel {i+1} of {user_prompt}"
            })
        
        return panels
    
    def display_results(self, result: Dict):
        """Display the storyboard results."""
        
        print("\n" + "="*60)
        print("🎬 STORYBOARD RESULTS")
        print("="*60)
        print(f"Prompt: {result['prompt']}")
        print(f"Panels: {len(result['panels'])}")
        if result['reference_images']:
            print(f"Reference Images: {len(result['reference_images'])}")
        print("-"*60)
        
        for i, (panel, image) in enumerate(zip(result['panels'], result['images'])):
            print(f"\n🎬 Panel {i+1}:")
            print(f"   Shot: {panel['shot_type']}")
            print(f"   Angle: {panel['camera_angle']}")
            print(f"   Description: {panel['description']}")
            if image:
                print(f"   🖼️  Image: {image}")
            else:
                print(f"   🖼️  Image: Not generated")
            print("-"*40)
    
    def save_results(self, result: Dict, filename: str = "storyboard_results.json"):
        """Save results to JSON file."""
        
        with open(filename, 'w') as f:
            json.dump(result, f, indent=2)
        
        print(f"\n💾 Results saved to {filename}")

def get_reference_images():
    """Get reference images from user input."""
    
    print("\n📁 Reference Images (optional)")
    print("="*40)
    print("You can provide reference images for character and environment consistency.")
    print("Supported formats: .png, .jpg, .jpeg")
    print("Leave empty to skip reference images.")
    
    reference_images = []
    
    while True:
        image_path = input("Enter path to reference image (or press Enter to finish): ").strip()
        
        if not image_path:
            break
            
        if os.path.exists(image_path):
            reference_images.append(image_path)
            print(f"  ✅ Added: {os.path.basename(image_path)}")
        else:
            print(f"  ❌ File not found: {image_path}")
    
    return reference_images

def main():
    """Main function to run the storyboard generator."""
    
    # Get API key
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("❌ Please set GEMINI_API_KEY environment variable")
        return
    
    # Initialize generator
    generator = StoryboardGenerator(api_key)
    
    # Get user input
    print("🎬 Gemini Storyboard Generator")
    print("="*40)
    
    user_prompt = input("Enter your story prompt: ").strip()
    if not user_prompt:
        user_prompt = "A hero discovers a mysterious village"
    
    try:
        num_panels = int(input("Number of panels (4, 8, or 12): ") or "4")
    except ValueError:
        num_panels = 4
    
    # Get reference images
    reference_images = get_reference_images()
    
    # Create storyboard
    result = generator.create_storyboard(user_prompt, num_panels, reference_images)
    
    # Display results
    generator.display_results(result)
    
    # Save results
    generator.save_results(result)

if __name__ == "__main__":
    main()
