# 🎬 StoryLine - AI-Powered Storyboard Generator

A complete storyboard generation tool with AI-powered image creation and a modern web interface. Built for game developers, filmmakers, and creative professionals.

## 🚀 Quick Start

### Prerequisites
- **Python 3.8+** for the backend
- **Node.js 18+** for the frontend
- **Git** for cloning the repository

### 1. Clone the Repository
```bash
git clone https://github.com/armanmarkarian/StorylineBRH.git
cd StorylineBRH
```

### 2. Set Up Environment Variables
Create a `.env` file in the root directory:
```bash
# Create .env file
touch .env
```

Add your Gemini API key to the `.env` file:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

**Get your API key:** Visit [Google AI Studio](https://makersuite.google.com/app/apikey) to create a free Gemini API key.

### 3. Backend Setup (Python)
```bash
# Install Python dependencies
pip install -r requirements.txt
```

### 4. Frontend Setup (Node.js)
```bash
# Install Node.js dependencies
npm install

# Start the development server
npm run dev
```

The frontend will be available at `http://localhost:3000`

## 🎯 Usage

### Option 1: Web Interface (Recommended)
1. Start the frontend: `npm run dev`
2. Open `http://localhost:3000` in your browser
3. Enter your story prompt
4. Upload reference images (optional)
5. Select number of scenes (4, 8, or 12)
6. Click "Generate Storyboard"

### Option 2: Command Line
```bash
python storyboard_generator.py
```

Follow the prompts to:
- Enter your story description
- Choose number of panels (4, 8, or 12)
- Add reference images (optional)

## 📁 Project Structure

```
StorylineBRH/
├── app/                    # Next.js frontend
│   ├── globals.css        # Global styles
│   ├── layout.tsx         # Root layout
│   └── page.tsx           # Main page
├── components/            # React components
│   ├── ImageUpload.tsx    # File upload component
│   ├── SceneSelector.tsx  # Scene count selector
│   ├── ThemeProvider.tsx  # Theme management
│   └── ThemeToggle.tsx    # Dark/light mode toggle
├── storyboard_generator.py # Python backend
├── requirements.txt       # Python dependencies
├── package.json          # Node.js dependencies
└── README.md            # This file
```

## 🎨 Features

### Frontend
- **Modern UI** with dark/light theme support
- **Drag & drop** image upload
- **Responsive design** for all devices
- **Real-time generation** with progress indicators
- **Professional styling** with orange accent colors

### Backend
- **AI-powered** storyboard generation using Gemini
- **Reference image** support for consistency
- **Multiple scene options** (4, 8, or 12 panels)
- **High-quality** image generation
- **JSON export** for integration

## 📂 Output

The generator creates:
- `storyboard_images/` - Generated PNG images
- `storyboard_results.json` - Complete storyboard data
- `uploads/` - User-uploaded reference images

## 🔧 Development

### Backend Development
```bash
# Run Python script directly
python storyboard_generator.py

# Install development dependencies
pip install -r requirements.txt
```

### Frontend Development
```bash
# Start development server
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Run linting
npm run lint
```

## 🌐 Deployment

### Frontend (Vercel - Recommended)
1. Push your code to GitHub
2. Connect your repository to [Vercel](https://vercel.com)
3. Deploy automatically

### Backend (Railway, Heroku, etc.)
1. Create a new project on your preferred platform
2. Connect your GitHub repository
3. Set environment variables (`GEMINI_API_KEY`)
4. Deploy

## 🎯 Example Usage

### Web Interface
1. **Enter prompt:** "A young detective discovers a mysterious village"
2. **Upload references:** Character image, environment texture
3. **Select scenes:** 8 panels for detailed story
4. **Generate:** AI creates cinematic storyboard

### Command Line
```bash
🎬 Gemini Storyboard Generator
========================================
Enter your story prompt: Steve discovers a mysterious village
Number of panels (4, 8, or 12): 4

📁 Reference Images (optional)
========================================
Enter path to reference image: steve.png
  ✅ Added: steve.png
Enter path to reference image: village.jpg
  ✅ Added: village.jpg
Enter path to reference image: (press Enter to finish)
```

## 💡 Tips for Best Results

### Reference Images
- **Use high-quality images** (PNG, JPG)
- **Include character designs** for consistency
- **Add environment textures** for style coherence
- **Keep images simple** and uncluttered

### Prompts
- **Be specific** about camera angles and shots
- **Include lighting details** (dramatic, soft, etc.)
- **Describe character emotions** and actions
- **Mention environment details** (time of day, weather)

## 🔧 Troubleshooting

### Common Issues

**Frontend won't start:**
```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

**Backend API errors:**
- Check your `GEMINI_API_KEY` in `.env`
- Verify internet connection
- Check API quota limits

**Images not generating:**
- Ensure reference images are valid formats
- Check file paths are correct
- Verify API key has image generation permissions

**Port conflicts:**
- Frontend: Change port in `package.json` scripts
- Backend: Modify port in Python script

### Getting Help
- Check the [Issues](https://github.com/armanmarkarian/StorylineBRH/issues) page
- Review the [Frontend README](README-frontend.md) for detailed setup
- Ensure all dependencies are installed correctly

## 🎉 Ready to Create!

Your StoryLine storyboard generator is ready to transform your creative ideas into professional storyboards. Start with the web interface for the best experience, or use the command line for quick generation.

**Happy storytelling!** 🎬✨