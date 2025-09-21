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
        """Generate images for each panel with rate limiting and retry logic."""
        
        print(f"  🎨 Generating {len(panels)} images with rate limiting...")
        images = []
        
        for i, panel in enumerate(panels):
            print(f"  🎨 Generating image {i+1}/{len(panels)}...")
            
            # Create prompt for this specific panel
            image_prompt = f"{panel['description']}, {panel['shot_type']}, {panel['camera_angle']}, high quality, detailed, cinematic"
            
            # Add reference image context
            if reference_images:
                image_prompt += f", consistent with reference images: {', '.join([os.path.basename(img) for img in reference_images])}"
            
            # Try to generate image with retry logic
            success = False
            max_retries = 3
            retry_delay = 2  # Start with 2 seconds
            
            for attempt in range(max_retries):
                try:
                    # Prepare content with reference images
                    content_parts = [image_prompt]
                    
                    # Add reference images to the content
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
                            "response_modalities": ["TEXT", "IMAGE"]
                        }
                    )
                    
                    # Debug: Print response structure
                    print(f"    🔍 Response has {len(response.candidates) if response.candidates else 0} candidates")
                    if response.candidates:
                        print(f"    🔍 First candidate has {len(response.candidates[0].content.parts) if response.candidates[0].content.parts else 0} parts")
                    
                    # Extract image data
                    if response.candidates and response.candidates[0].content.parts:
                        for part_idx, part in enumerate(response.candidates[0].content.parts):
                            print(f"    🔍 Part {part_idx}: type={type(part).__name__}")
                            if hasattr(part, 'inline_data') and part.inline_data:
                                # Debug: Print image data info
                                image_data = part.inline_data.data
                                print(f"    📊 Image data length: {len(image_data)} characters")
                                print(f"    📊 MIME type: {part.inline_data.mime_type}")
                                
                                # Save image
                                image_path = self._save_image(image_data, f"panel_{i+1}")
                                if image_path:
                                    images.append(image_path)
                                    print(f"    ✅ Saved: {image_path}")
                                    success = True
                                    break
                                else:
                                    print(f"    ❌ Failed to save image for panel {i+1}")
                            elif hasattr(part, 'text'):
                                print(f"    📝 Text part: {part.text[:100]}...")
                            else:
                                print(f"    ❓ Unknown part type: {dir(part)}")
                    
                    if success:
                        break
                    else:
                        print(f"    ⚠️ No image generated for panel {i+1}, attempt {attempt+1}")
                        
                except Exception as e:
                    error_msg = str(e).lower()
                    if "quota" in error_msg or "rate" in error_msg or "limit" in error_msg:
                        print(f"    ⚠️ Rate limit hit for panel {i+1}, attempt {attempt+1}: {e}")
                        if attempt < max_retries - 1:
                            print(f"    ⏳ Waiting {retry_delay} seconds before retry...")
                            time.sleep(retry_delay)
                            retry_delay *= 2  # Exponential backoff
                        else:
                            print(f"    ❌ Max retries reached for panel {i+1}")
                    else:
                        print(f"    ❌ Error generating image {i+1}: {e}")
                        break
            
            if not success:
                images.append(None)
                print(f"    ❌ Failed to generate image for panel {i+1}")
            
            # Add delay between requests to avoid rate limiting
            if i < len(panels) - 1:  # Don't wait after the last image
                print(f"    ⏳ Waiting 3 seconds before next request...")
                time.sleep(3)
        
        return images
    
    def _save_image(self, image_data: str, filename: str) -> str:
        """Save base64 image data to file."""
        
        # Create output directory
        os.makedirs("storyboard_images", exist_ok=True)
        
        try:
            # Decode base64 data
            decoded_data = base64.b64decode(image_data)
            print(f"    📊 Decoded image size: {len(decoded_data)} bytes")
            
            # Try to determine file extension from data
            file_extension = ".png"  # Default to PNG
            
            # Check for common image format headers
            if decoded_data.startswith(b'\xff\xd8\xff'):
                file_extension = ".jpg"
            elif decoded_data.startswith(b'\x89PNG'):
                file_extension = ".png"
            elif decoded_data.startswith(b'RIFF') and b'WEBP' in decoded_data[:12]:
                file_extension = ".webp"
            
            # Save image
            file_path = f"storyboard_images/{filename}{file_extension}"
            with open(file_path, 'wb') as f:
                f.write(decoded_data)
            
            print(f"    📊 Saved as: {file_extension}")
            return file_path
            
        except Exception as e:
            print(f"    ❌ Error saving image: {e}")
            # Fallback: save as PNG anyway
            file_path = f"storyboard_images/{filename}.png"
            try:
                with open(file_path, 'wb') as f:
                    f.write(base64.b64decode(image_data))
                return file_path
            except Exception as e2:
                print(f"    ❌ Fallback save also failed: {e2}")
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
