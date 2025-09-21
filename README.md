# 🎬 Gemini Storyboard Generator

A simple tool that uses Gemini AI to create storyboards with images.

## 🚀 Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the generator:**
   ```bash
   python storyboard_generator.py
   ```

## 📁 Reference Images

### **Where to put reference images:**

You can put reference images **anywhere** on your computer. The script will ask you for the full path to each image.

### **Example workflow:**

1. **Create a folder for your project:**
   ```bash
   mkdir my_storyboard_project
   cd my_storyboard_project
   ```

2. **Add your reference images:**
   - `character.png` - Your main character
   - `environment.jpg` - Your game world/environment
   - `villager.png` - Other characters

3. **Run the script:**
   ```bash
   python storyboard_generator.py
   ```

4. **When prompted for reference images:**
   ```
   Enter path to reference image: /Users/yourname/my_storyboard_project/character.png
   Enter path to reference image: /Users/yourname/my_storyboard_project/environment.jpg
   Enter path to reference image: (press Enter to finish)
   ```

### **Supported image formats:**
- `.png`
- `.jpg`
- `.jpeg`

### **What reference images do:**
- **Character consistency** - Keep the same character design across all panels
- **Environment style** - Maintain consistent world/art style
- **Visual coherence** - Ensure all images look like they belong together

## 🎯 Example Usage

```
🎬 Gemini Storyboard Generator
========================================
Enter your story prompt: Steve discovers a mysterious village
Number of panels (4, 8, or 12): 4

📁 Reference Images (optional)
========================================
You can provide reference images for character and environment consistency.
Supported formats: .png, .jpg, .jpeg
Leave empty to skip reference images.
Enter path to reference image: steve.png
  ✅ Added: steve.png
Enter path to reference image: village.jpg
  ✅ Added: village.jpg
Enter path to reference image: (press Enter to finish)
```

## 📂 Output

The script creates:
- `storyboard_images/` - Generated storyboard images
- `storyboard_results.json` - Complete storyboard data

## 🎨 How It Works

1. **Gemini expands your prompt** into detailed storyboard panels
2. **Gemini 2.5 Flash Image Preview** generates images using your reference images for consistency
3. **Results are saved** as both images and JSON data

## 💡 Tips

- **Use high-quality reference images** for better results
- **Include both character and environment** references for best consistency
- **Keep reference images simple** - clear, uncluttered images work best
- **Test with different prompts** to see how Gemini interprets your references

## 🔧 Troubleshooting

- **Images not found?** Use full file paths (e.g., `/Users/yourname/folder/image.png`)
- **No images generated?** Check your API key and internet connection
- **Poor quality?** Try different reference images or adjust your prompt

## 🎉 Ready to Create!

Your storyboard generator is ready to use with reference images for consistent, professional results!
