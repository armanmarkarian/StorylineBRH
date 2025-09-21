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
import random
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
        """Generate images for each panel using Gemini 2.5 Flash Image Preview with enhanced retry logic."""
        
        print(f"  🎨 Generating {len(panels)} images with enhanced retry logic...")
        images = []
        
        for i, panel in enumerate(panels):
            print(f"  🎨 Generating image {i+1}/{len(panels)}...")
            
            # Enhanced retry logic with exponential backoff and jitter
            max_retries = 5  # Increased from 3
            base_delay = 3   # Reduced base delay
            success = False
            
            for attempt in range(max_retries):
                try:
                    # Add jitter to prevent thundering herd
                    if attempt > 0:
                        jitter = random.uniform(0.5, 1.5)
                        delay = (base_delay * (2 ** attempt)) + jitter
                        print(f"    ⏳ Waiting {delay:.1f} seconds before retry {attempt+1}...")
                        time.sleep(delay)
                    
                    # Create enhanced prompt with consistency instructions
                    base_prompt = f"{panel['description']}, {panel['shot_type']}, {panel['camera_angle']}"
                    consistency_prompt = "Maintain consistent character design, environment style, and visual continuity with previous panels. High quality, detailed, cinematic style."
                    
                    if i > 0:  # Add consistency note for panels after the first
                        consistency_prompt += f" This is panel {i+1} of {len(panels)} - ensure visual consistency with previous panels."
                    
                    prompt = f"{base_prompt}, {consistency_prompt}"
                    
                    # Prepare content - start with text prompt
                    content_parts = [prompt]
                    
                    # Add reference images using PIL (if any) - limit to 2 to avoid overload
                    if reference_images:
                        # Use only first 2 reference images to reduce complexity
                        limited_refs = reference_images[:2]
                        for ref_img in limited_refs:
                            if os.path.exists(ref_img):
                                try:
                                    # Open image with PIL for better compatibility
                                    pil_image = PIL.Image.open(ref_img)
                                    # Resize large images to reduce processing load
                                    if pil_image.size[0] > 1024 or pil_image.size[1] > 1024:
                                        pil_image.thumbnail((1024, 1024), PIL.Image.Resampling.LANCZOS)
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
                            "response_modalities": ["TEXT", "IMAGE"],
                            "temperature": 0.7,  # Add some randomness to avoid identical failures
                            "max_output_tokens": 1024
                        }
                    )
                    
                    # Extract and save image
                    if response.candidates and response.candidates[0].content.parts:
                        for part in response.candidates[0].content.parts:
                            if hasattr(part, 'inline_data') and part.inline_data:
                                # Debug: print the data type
                                if attempt == 0:  # Only print on first attempt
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
                    if any(keyword in error_msg for keyword in ["500", "internal", "quota", "rate", "limit", "timeout", "service"]):
                        print(f"    ⚠️ API error (attempt {attempt+1}): {e}")
                        if attempt < max_retries - 1:
                            continue  # Will sleep before next attempt
                        else:
                            print(f"    ❌ Max retries reached for panel {i+1}")
                    else:
                        print(f"    ❌ Non-retryable error: {e}")
                        break
            
            if not success:
                images.append(None)
                print(f"    ❌ Failed to generate image for panel {i+1} after {max_retries} attempts")
            
            # Adaptive delay between requests based on success/failure
            if i < len(panels) - 1:
                if success:
                    # Shorter delay for successful requests
                    wait_time = random.uniform(2, 4)
                else:
                    # Longer delay after failures to let API recover
                    wait_time = random.uniform(8, 12)
                print(f"    ⏳ Waiting {wait_time:.1f} seconds before next request...")
                time.sleep(wait_time)
        
        return images
    
    def _generate_single_image(self, panel: Dict, reference_images: List[str] = None, panel_number: int = 1, original_panel: Dict = None) -> str:
        """Generate a single image for a specific panel with enhanced consistency preservation."""
        
        print(f"  🎨 Regenerating image for panel {panel_number} with enhanced consistency preservation...")
        
        # Enhanced retry logic with exponential backoff and jitter
        max_retries = 5
        base_delay = 3
        success = False
        
        for attempt in range(max_retries):
            try:
                # Add jitter to prevent thundering herd
                if attempt > 0:
                    jitter = random.uniform(0.5, 1.5)
                    delay = (base_delay * (2 ** attempt)) + jitter
                    print(f"    ⏳ Waiting {delay:.1f} seconds before retry {attempt+1}...")
                    time.sleep(delay)
                
                # Create enhanced prompt with old vs new comparison
                if original_panel:
                    # Build old and new prompts for direct comparison
                    old_prompt = f"{original_panel['description']}, {original_panel['shot_type']}, {original_panel['camera_angle']}"
                    new_prompt = f"{panel['description']}, {panel['shot_type']}, {panel['camera_angle']}"
                    
                    # Create detailed comparison prompt
                    comparison_prompt = f"""
ORIGINAL PROMPT: "{old_prompt}"
NEW PROMPT: "{new_prompt}"

CRITICAL INSTRUCTION: Generate an image that is EXACTLY IDENTICAL to the original image, except for the specific changes mentioned in the NEW PROMPT. 

ANALYSIS OF CHANGES:
"""
                    
                    # Analyze what changed
                    changes = []
                    if original_panel.get('shot_type') != panel.get('shot_type'):
                        changes.append(f"• Shot type changed from '{original_panel['shot_type']}' to '{panel['shot_type']}'")
                    if original_panel.get('camera_angle') != panel.get('camera_angle'):
                        changes.append(f"• Camera angle changed from '{original_panel['camera_angle']}' to '{panel['camera_angle']}'")
                    if original_panel.get('description') != panel.get('description'):
                        changes.append(f"• Description updated with new details")
                    
                    if changes:
                        comparison_prompt += "\n".join(changes)
                        comparison_prompt += f"""

PRESERVATION REQUIREMENTS:
- Keep ALL characters exactly the same (appearance, clothing, positioning, expressions)
- Keep ALL environment/background elements exactly the same (location, objects, lighting, colors)
- Keep ALL composition elements exactly the same (framing, perspective, visual style)
- Keep ALL artistic style exactly the same (rendering, color palette, mood)

ONLY CHANGE: The specific elements mentioned in the changes above. Everything else must remain pixel-perfect identical to the original image.

Generate the image using the NEW PROMPT but with maximum preservation of the original visual elements."""
                    else:
                        comparison_prompt += "• No changes detected - generate identical image to original"
                    
                    prompt = comparison_prompt
                else:
                    # Fallback for when no original panel is provided
                    base_prompt = f"{panel['description']}, {panel['shot_type']}, {panel['camera_angle']}"
                    consistency_prompt = "Maintain consistent character design, environment style, and visual continuity. High quality, detailed, cinematic style."
                    prompt = f"{base_prompt}, {consistency_prompt}"
                
                # Prepare content - start with text prompt
                content_parts = [prompt]
                
                # Add reference images using PIL (if any) - limit to 2 to avoid overload
                if reference_images:
                    # Use only first 2 reference images to reduce complexity
                    limited_refs = reference_images[:2]
                    for ref_img in limited_refs:
                        if os.path.exists(ref_img):
                            try:
                                # Open image with PIL for better compatibility
                                pil_image = PIL.Image.open(ref_img)
                                # Resize large images to reduce processing load
                                if pil_image.size[0] > 1024 or pil_image.size[1] > 1024:
                                    pil_image.thumbnail((1024, 1024), PIL.Image.Resampling.LANCZOS)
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
                        "response_modalities": ["TEXT", "IMAGE"],
                        "temperature": 0.1,  # Very low temperature for maximum consistency
                        "max_output_tokens": 1024
                    }
                )
                
                # Extract and save image
                if response.candidates and response.candidates[0].content.parts:
                    for part in response.candidates[0].content.parts:
                        if hasattr(part, 'inline_data') and part.inline_data:
                            # Debug: print the data type
                            if attempt == 0:  # Only print on first attempt
                                print(f"    🔍 Image data type: {type(part.inline_data.data)}")
                                print(f"    🔍 Image data length: {len(part.inline_data.data)}")
                            
                            image_path = self._save_image(part.inline_data.data, f"panel_{panel_number}")
                            if image_path:
                                print(f"    ✅ Saved: {image_path}")
                                success = True
                                return image_path
                    
                    if not success:
                        print(f"    ⚠️ No image in response parts (attempt {attempt+1})")
                else:
                    print(f"    ⚠️ No response candidates (attempt {attempt+1})")
                
                if success:
                    break
                    
            except Exception as e:
                error_msg = str(e).lower()
                if any(keyword in error_msg for keyword in ["500", "internal", "quota", "rate", "limit", "timeout", "service"]):
                    print(f"    ⚠️ API error (attempt {attempt+1}): {e}")
                    if attempt < max_retries - 1:
                        continue  # Will sleep before next attempt
                    else:
                        print(f"    ❌ Max retries reached for panel {panel_number}")
                else:
                    print(f"    ❌ Non-retryable error: {e}")
                    break
        
        if not success:
            print(f"    ❌ Failed to generate image for panel {panel_number} after {max_retries} attempts")
            return None
        
        return None
    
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
