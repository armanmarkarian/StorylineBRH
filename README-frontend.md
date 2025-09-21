# Storyboard Generator Frontend

A sleek, modern frontend for the AI-powered storyboard generator built with Next.js, TypeScript, and Tailwind CSS.

## Features

- **Modern UI**: Clean, responsive design with light/dark theme support
- **Storyboard Prompt**: Rich text input for describing your storyboard
- **Reference Images**: Drag & drop image upload with preview
- **Scene Selection**: Choose between 4, 8, or 12 scenes
- **Theme Toggle**: Switch between light and dark modes
- **Orange Accent**: Beautiful orange color scheme as requested

## Tech Stack

- **Next.js 14**: React framework with App Router
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first CSS framework
- **Lucide React**: Beautiful icons
- **next-themes**: Theme management

## Getting Started

### Prerequisites

- Node.js (v18 or higher)
- npm or yarn
- Python 3.8+ (for backend)
- Git

### Installation from GitHub

1. **Clone the repository:**
   ```bash
   git clone https://github.com/armanmarkarian/StorylineBRH.git
   cd StorylineBRH
   ```

2. **Set up environment variables:**
   ```bash
   # Create .env file
   touch .env
   ```
   
   Add your Gemini API key to `.env`:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

3. **Install Python dependencies (Backend):**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install Node.js dependencies (Frontend):**
   ```bash
   npm install
   ```

5. **Start the development server:**
   ```bash
   npm run dev
   ```

6. **Open your browser:**
   Navigate to [http://localhost:3000](http://localhost:3000)

### Windows Users

If you encounter issues with npm not being recognized:

1. **Add Node.js to PATH:**
   ```powershell
   $env:PATH = "D:\NodeJS;" + $env:PATH
   ```

2. **Use the batch file:**
   ```bash
   .\run-dev.bat
   ```

3. **Or run directly:**
   ```bash
   D:\NodeJS\node.exe .\node_modules\.bin\next dev
   ```

## Project Structure

```
├── app/
│   ├── globals.css          # Global styles and Tailwind directives
│   ├── layout.tsx           # Root layout with theme provider
│   └── page.tsx             # Main page component
├── components/
│   ├── ThemeProvider.tsx    # Theme context provider
│   ├── ThemeToggle.tsx      # Theme toggle button
│   ├── ImageUpload.tsx      # Drag & drop image upload
│   └── SceneSelector.tsx    # Scene count selector
├── next.config.js           # Next.js configuration
├── tailwind.config.js       # Tailwind CSS configuration
├── tsconfig.json            # TypeScript configuration
└── package.json             # Dependencies and scripts
```

## Customization

### Colors

The app uses a custom orange color scheme defined in `tailwind.config.js`:

```javascript
colors: {
  orange: {
    50: '#fff7ed',
    500: '#f97316',
    600: '#ea580c',
    // ... more shades
  }
}
```

### Theme

The app supports light and dark themes using `next-themes`. The theme toggle is located in the header.

### Components

All components are built with accessibility in mind and include:
- Keyboard navigation support
- Screen reader compatibility
- Focus management
- ARIA labels

## API Integration

The frontend is ready to integrate with the Python backend. The `handleGenerate` function in `app/page.tsx` is set up to make API calls to your storyboard generator.

### Backend Integration

To connect with your Python backend:

1. **Update the API endpoint** in `app/page.tsx`
2. **Handle file uploads** for reference images
3. **Implement progress tracking** for long-running generation
4. **Add result display** for generated storyboards

## Development

### Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run start` - Start production server
- `npm run lint` - Run ESLint

### Code Style

- Use TypeScript for all components
- Follow React best practices
- Use Tailwind CSS for styling
- Implement proper error handling
- Add loading states for better UX

## Deployment

### Vercel (Recommended)

1. Push your code to GitHub
2. Connect your repository to Vercel
3. Deploy automatically

### Other Platforms

The app can be deployed to any platform that supports Next.js:
- Netlify
- AWS Amplify
- Railway
- DigitalOcean App Platform

## Troubleshooting

### Common Issues

1. **Node not found**: Add Node.js to your PATH
2. **PowerShell execution policy**: Use the batch file or run directly
3. **Port 3000 in use**: Change the port in `package.json`
4. **Build errors**: Check TypeScript errors and dependencies

### Getting Help

- Check the Next.js documentation
- Review Tailwind CSS guides
- Look at the component examples in the codebase

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is part of the Storyboard Generator application.
