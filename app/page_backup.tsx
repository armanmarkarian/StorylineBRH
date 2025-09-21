'use client'

import React, { useState } from 'react'
import { Wand2, Upload, Film, Palette } from 'lucide-react'
import { ThemeToggle } from '@/components/ThemeToggle'
import { ImageUpload } from '@/components/ImageUpload'
import { SceneSelector } from '@/components/SceneSelector'

export default function Home() {
  const [prompt, setPrompt] = useState('')
  const [referenceImages, setReferenceImages] = useState<File[]>([])
  const [selectedScenes, setSelectedScenes] = useState(4)
  const [isGenerating, setIsGenerating] = useState(false)

  const handleGenerate = async () => {
    if (!prompt.trim()) {
      alert('Please enter a storyboard prompt')
      return
    }

    setIsGenerating(true)
    
    try {
      // TODO: Implement API call to backend
      console.log('Generating storyboard with:', {
        prompt,
        referenceImages: referenceImages.length,
        scenes: selectedScenes
      })
      
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 2000))
      
      alert('Storyboard generation started! (This is a demo)')
    } catch (error) {
      console.error('Error generating storyboard:', error)
      alert('Error generating storyboard. Please try again.')
    } finally {
      setIsGenerating(false)
    }
  }

  return (
    <div className="min-h-screen bg-white dark:bg-gray-900 transition-colors">
      {/* Header */}
      <header className="border-b border-gray-200 dark:border-gray-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-orange-500 rounded-lg">
                <Palette className="h-6 w-6 text-white" />
              </div>
              <h1 className="text-xl font-bold text-gray-900 dark:text-white">
                Storyboard Generator
              </h1>
            </div>
            <ThemeToggle />
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="space-y-8">
          {/* Hero Section */}
          <div className="text-center space-y-4">
            <h2 className="text-3xl font-bold text-gray-900 dark:text-white">
              Create Cinematic Storyboards
            </h2>
            <p className="text-lg text-gray-600 dark:text-gray-400 max-w-2xl mx-auto">
              Transform your ideas into visual storyboards with AI. Upload reference images, 
              describe your story, and generate professional storyboards in minutes.
            </p>
          </div>

          {/* Storyboard Prompt */}
          <div className="space-y-4">
            <div className="flex items-center gap-2">
              <Wand2 className="h-5 w-5 text-orange-500" />
              <h3 className="text-lg font-semibold">Storyboard Prompt</h3>
            </div>
            <textarea
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="Describe your storyboard... (e.g., 'A young detective discovers a mysterious letter in an old library, leading to a thrilling chase through the city streets')"
              className="w-full p-4 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent bg-white dark:bg-gray-800 text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400 resize-none"
              rows={4}
            />
          </div>

          {/* Reference Images */}
          <div className="space-y-4">
            <div className="flex items-center gap-2">
              <Upload className="h-5 w-5 text-orange-500" />
              <h3 className="text-lg font-semibold">Reference Images (Optional)</h3>
            </div>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Upload reference images to guide the style and composition of your storyboard.
            </p>
            <ImageUpload 
              onImagesChange={setReferenceImages}
              maxImages={5}
            />
          </div>

          {/* Scene Selector */}
          <SceneSelector 
            selectedScenes={selectedScenes}
            onScenesChange={setSelectedScenes}
          />

          {/* Generate Button */}
          <div className="flex justify-center pt-4">
            <button
              onClick={handleGenerate}
              disabled={isGenerating || !prompt.trim()}
              className="inline-flex items-center gap-2 px-8 py-4 bg-orange-500 hover:bg-orange-600 disabled:bg-gray-400 disabled:cursor-not-allowed text-white font-semibold rounded-lg transition-colors"
            >
              {isGenerating ? (
                <>
                  <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                  Generating...
                </>
              ) : (
                <>
                  <Wand2 className="h-5 w-5" />
                  Generate Storyboard
                </>
              )}
            </button>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-gray-200 dark:border-gray-700 mt-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="text-center text-gray-600 dark:text-gray-400">
            <p>Powered by AI • Built with Next.js and Tailwind CSS</p>
          </div>
        </div>
      </footer>
    </div>
  )
}
