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
import PIL.Image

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

IMPORTANT: Maintain visual consistency across all panels:
- Keep character designs, clothing, and appearance consistent unless the story specifically requires changes
- Maintain consistent environment/background style and lighting
- Use the same art style and visual approach throughout
- Ensure continuity in character positioning and scene composition

For each panel, provide:
- shot_type: (Wide Shot, Medium Shot, Close-up, etc.)
- camera_angle: (High angle, Low angle, Eye-level, etc.)
- description: (Detailed visual description for image generation, emphasizing consistency with previous panels and reference images)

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
        """Generate images for each panel using Gemini 2.5 Flash Image Preview with retry logic."""
        
        print(f"  🎨 Generating {len(panels)} images with retry logic...")
        images = []
        
        for i, panel in enumerate(panels):
            print(f"  🎨 Generating image {i+1}/{len(panels)}...")
            
            # Retry logic for failed generations
            max_retries = 3
            retry_delay = 5  # Start with 5 seconds
            success = False
            
            for attempt in range(max_retries):
                try:
                    # Create enhanced prompt with consistency instructions
                    base_prompt = f"{panel['description']}, {panel['shot_type']}, {panel['camera_angle']}"
                    consistency_prompt = "Maintain consistent character design, environment style, and visual continuity with previous panels. High quality, detailed, cinematic style."
                    
                    if i > 0:  # Add consistency note for panels after the first
                        consistency_prompt += f" This is panel {i+1} of {len(panels)} - ensure visual consistency with previous panels."
                    
                    prompt = f"{base_prompt}, {consistency_prompt}"
                    
                    # Prepare content - start with text prompt
                    content_parts = [prompt]
                    
                    # Add reference images using PIL (if any)
                    if reference_images:
                        for ref_img in reference_images:
                            if os.path.exists(ref_img):
                                try:
                                    # Open image with PIL for better compatibility
                                    pil_image = PIL.Image.open(ref_img)
                                    content_parts.append(pil_image)
                                    if attempt == 0:  # Only print on first attempt
                                        print(f"    📎 Added reference: {os.path.basename(ref_img)}")
                                except Exception as e:
                                    if attempt == 0:  # Only print on first attempt
                                        print(f"    ⚠️ Could not load reference image {ref_img}: {e}")
                    
                    # Generate image with correct response modalities
                    response = self.image_model.generate_content(
                        content_parts,
                        generation_config={
                            "response_modalities": ["TEXT", "IMAGE"]
                        }
                    )
                    
                    # Extract and save image
                    if response.candidates and response.candidates[0].content.parts:
                        for part in response.candidates[0].content.parts:
                            if hasattr(part, 'inline_data') and part.inline_data:
                                # Debug: print the data type
                                print(f"    🔍 Image data type: {type(part.inline_data.data)}")
                                print(f"    🔍 Image data length: {len(part.inline_data.data)}")
                                
                                image_path = self._save_image(part.inline_data.data, f"panel_{i+1}")
                                if image_path:
                                    images.append(image_path)
                                    print(f"    ✅ Saved: {image_path}")
                                    success = True
                                    break
                        
                        if not success:
                            print(f"    ⚠️ No image in response parts (attempt {attempt+1})")
                    else:
                        print(f"    ⚠️ No response candidates (attempt {attempt+1})")
                    
                    if success:
                        break
                        
                except Exception as e:
                    error_msg = str(e).lower()
                    if "500" in error_msg or "internal" in error_msg or "quota" in error_msg or "rate" in error_msg:
                        print(f"    ⚠️ API error (attempt {attempt+1}): {e}")
                        if attempt < max_retries - 1:
                            print(f"    ⏳ Waiting {retry_delay} seconds before retry...")
                            time.sleep(retry_delay)
                            retry_delay *= 2  # Exponential backoff
                        else:
                            print(f"    ❌ Max retries reached for panel {i+1}")
                    else:
                        print(f"    ❌ Non-retryable error: {e}")
                        break
            
            if not success:
                images.append(None)
                print(f"    ❌ Failed to generate image for panel {i+1} after {max_retries} attempts")
            
            # Wait between requests to avoid rate limits (longer wait after retries)
            if i < len(panels) - 1:
                wait_time = 5 if success else 10  # Longer wait if we had to retry
                print(f"    ⏳ Waiting {wait_time} seconds before next request...")
                time.sleep(wait_time)
        
        return images
    
    def _save_image(self, image_data, filename: str) -> str:
        """Save image data to file."""
        
        try:
            # Create output directory
            os.makedirs("storyboard_images", exist_ok=True)
            
            # Handle different data types
            if isinstance(image_data, bytes):
                # If it's already bytes, use it directly (this is the correct case for Gemini 2.5)
                decoded_data = image_data
            elif isinstance(image_data, str):
                # If it's a string, it's base64 encoded
                decoded_data = base64.b64decode(image_data)
            else:
                # Try to convert to string first, then decode
                decoded_data = base64.b64decode(str(image_data))
            
            # Save image
            file_path = f"storyboard_images/{filename}.png"
            with open(file_path, 'wb') as f:
                f.write(decoded_data)
            
            print(f"    💾 Image saved: {len(decoded_data)} bytes")
            return file_path
            
        except Exception as e:
            print(f"    ❌ Error saving image: {e}")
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
                print(f"   ��️  Image: {image}")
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
