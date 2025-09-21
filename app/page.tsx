'use client'

import React, { useState } from 'react'
import { useRouter } from 'next/navigation'
import { Wand2, Upload, Film, Palette, Zap, Layers, Download, Image as ImageIcon, Check, Star } from 'lucide-react'
import { ThemeToggle } from '@/components/ThemeToggle'
import { ImageUpload } from '@/components/ImageUpload'
import { SceneSelector } from '@/components/SceneSelector'

export default function Home() {
  const router = useRouter()
  const [prompt, setPrompt] = useState('')
  const [referenceImages, setReferenceImages] = useState<File[]>([])
  const [selectedScenes, setSelectedScenes] = useState(4)
  const [isGenerating, setIsGenerating] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleGenerate = async () => {
    if (!prompt.trim()) {
      setError('Please enter a storyboard prompt')
      return
    }

    setIsGenerating(true)
    setError(null)
    
    try {
      // Create FormData for file upload
      const formData = new FormData()
      formData.append('prompt', prompt)
      formData.append('num_panels', selectedScenes.toString())
      
      // Add reference images
      referenceImages.forEach((file) => {
        formData.append('reference_images', file)
      })

      // Call backend API
      const response = await fetch('http://localhost:8000/api/generate', {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.error || 'Failed to generate storyboard')
      }

      const result = await response.json()
      
      if (result.success) {
        // Redirect to results page
        router.push(`/results/${result.session_id}`)
      } else {
        throw new Error(result.error || 'Failed to generate storyboard')
      }
      
    } catch (error) {
      console.error('Error generating storyboard:', error)
      setError(error instanceof Error ? error.message : 'Error generating storyboard. Please try again.')
    } finally {
      setIsGenerating(false)
    }
  }

  const features = [
    {
      title: "AI-Powered Generation",
      description: "Transform your ideas into professional storyboards using advanced AI technology.",
      image: "🎨"
    },
    {
      title: "Rapid Iteration",
      description: "Create multiple versions quickly and refine your vision with instant feedback.",
      image: "⚡"
    },
    {
      title: "Professional Quality",
      description: "Generate cinematic-quality storyboards that meet industry standards.",
      image: "🎬"
    },
    {
      title: "Custom Styling",
      description: "Upload reference images to guide the AI and maintain your unique visual style.",
      image: "🎭"
    },
    {
      title: "Flexible Scenes",
      description: "Choose from 4, 8, or 12 scenes to match your project's complexity.",
      image: "📽️"
    },
    {
      title: "Export Ready",
      description: "Download high-resolution images ready for presentations and production.",
      image: "📤"
    }
  ]

  const featureIcons = [
    { icon: Upload, label: "Asset Upload" },
    { icon: Zap, label: "Rapid AI" },
    { icon: Layers, label: "Node-based UI" },
    { icon: Download, label: "Export All" },
    { icon: ImageIcon, label: "High Quality" },
    { icon: Film, label: "Cinematic" }
  ]

  const pricingPlans = [
    {
      name: "Free",
      price: "$0",
      period: "forever",
      features: [
        "4 scenes per storyboard",
        "Basic AI generation",
        "Standard quality exports",
        "Community support"
      ],
      popular: false
    },
    {
      name: "Pro",
      price: "$12",
      period: "month",
      features: [
        "Up to 12 scenes per storyboard",
        "Advanced AI generation",
        "High-resolution exports",
        "Reference image uploads",
        "Priority support",
        "Custom styling options"
      ],
      popular: true
    },
    {
      name: "Studio",
      price: "$36",
      period: "month",
      features: [
        "Unlimited scenes",
        "Premium AI models",
        "4K export quality",
        "Batch processing",
        "API access",
        "White-label options",
        "Dedicated support"
      ],
      popular: false
    }
  ]

  return (
    <div className="min-h-screen bg-white dark:bg-gray-900 transition-colors font-inter">
      {/* Header */}
      <header className="border-b border-gray-200 dark:border-gray-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-orange-500 rounded-lg">
                <Palette className="h-6 w-6 text-white" />
              </div>
              <h1 className="text-xl font-bold text-gray-900 dark:text-white">
                StoryLine
              </h1>
            </div>
            <ThemeToggle />
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Hero Section */}
        <section className="text-center py-16 space-y-6">
          <div className="space-y-4">
            <p className="text-orange-500 font-medium text-lg">tell your tale</p>
            <h1 className="text-6xl md:text-7xl font-bold text-gray-900 dark:text-white">
              StoryLine<sup className="text-2xl">®</sup>
            </h1>
            <h2 className="text-2xl md:text-3xl font-semibold text-gray-800 dark:text-gray-200">
              Create. Direct. Iterate.
            </h2>
            <p className="text-lg text-gray-500 dark:text-gray-400 max-w-2xl mx-auto">
              Storyboarding powered by AI, Built for game design.
            </p>
          </div>
        </section>

        {/* Storyboard Prompt Section */}
        <section className="py-16 space-y-8">
          <div className="text-center space-y-4">
            <h3 className="text-3xl font-bold text-gray-900 dark:text-white">
              Start Your Story
            </h3>
            <p className="text-lg text-gray-600 dark:text-gray-400">
              Describe your scene and let AI bring it to life
            </p>
          </div>

          <div className="max-w-4xl mx-auto space-y-6">
            {/* Error Message */}
            {error && (
              <div className="bg-red-50 dark:bg-red-950/20 border border-red-200 dark:border-red-800 rounded-lg p-4">
                <p className="text-red-800 dark:text-red-200 text-sm">{error}</p>
              </div>
            )}

            {/* Storyboard Prompt */}
            <div className="space-y-4">
              <div className="flex items-center gap-2">
                <Wand2 className="h-5 w-5 text-orange-500" />
                <h4 className="text-lg font-semibold">Scene Description</h4>
              </div>
              <textarea
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                placeholder="Describe your scene... (e.g., 'A young detective discovers a mysterious letter in an old library, leading to a thrilling chase through the city streets')"
                className="w-full p-4 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent bg-white dark:bg-gray-800 text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400 resize-none"
                rows={4}
                disabled={isGenerating}
              />
            </div>

            {/* Reference Images */}
            <div className="space-y-4">
              <div className="flex items-center gap-2">
                <Upload className="h-5 w-5 text-orange-500" />
                <h4 className="text-lg font-semibold">Reference Images (Optional)</h4>
              </div>
              <p className="text-sm text-gray-600 dark:text-gray-400">
                Upload reference images to guide the style and composition of your storyboard.
              </p>
              <ImageUpload 
                onImagesChange={setReferenceImages}
                maxImages={5}
                disabled={isGenerating}
              />
            </div>

            {/* Scene Selector */}
            <SceneSelector 
              selectedScenes={selectedScenes}
              onScenesChange={setSelectedScenes}
              disabled={isGenerating}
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

            {/* Backend Status */}
            <div className="text-center">
              <p className="text-sm text-gray-500 dark:text-gray-400">
                Make sure the backend server is running on{' '}
                <code className="bg-gray-100 dark:bg-gray-800 px-2 py-1 rounded text-xs">
                  http://localhost:8000
                </code>
              </p>
            </div>
          </div>
        </section>

        {/* Features Grid */}
        <section className="py-16">
          <div className="text-center space-y-4 mb-12">
            <h3 className="text-3xl font-bold text-gray-900 dark:text-white">
              Powerful Features
            </h3>
            <p className="text-lg text-gray-600 dark:text-gray-400">
              Everything you need to create professional storyboards
            </p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature, index) => (
              <div key={index} className="text-center space-y-4 p-6 rounded-lg border border-gray-200 dark:border-gray-700 hover:border-orange-300 dark:hover:border-orange-600 transition-colors">
                <div className="text-4xl">{feature.image}</div>
                <h4 className="text-xl font-semibold text-gray-900 dark:text-white">
                  {feature.title}
                </h4>
                <p className="text-gray-600 dark:text-gray-400">
                  {feature.description}
                </p>
              </div>
            ))}
          </div>
        </section>

        {/* Feature Icons Row */}
        <section className="py-16 border-t border-gray-200 dark:border-gray-700">
          <div className="flex flex-wrap justify-center items-center gap-8 md:gap-12">
            {featureIcons.map((item, index) => (
              <div key={index} className="flex flex-col items-center space-y-2">
                <div className="p-3 bg-orange-100 dark:bg-orange-900/30 rounded-lg">
                  <item.icon className="h-6 w-6 text-orange-600 dark:text-orange-400" />
                </div>
                <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
                  {item.label}
                </span>
              </div>
            ))}
          </div>
        </section>

        {/* Pricing Section */}
        <section className="py-16">
          <div className="text-center space-y-4 mb-12">
            <h3 className="text-3xl font-bold text-gray-900 dark:text-white">
              Choose Your Plan
            </h3>
            <p className="text-lg text-gray-600 dark:text-gray-400">
              Start free, upgrade when you're ready
            </p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl mx-auto">
            {pricingPlans.map((plan, index) => (
              <div key={index} className={`relative p-8 rounded-lg border-2 transition-all ${
                plan.popular 
                  ? 'border-orange-500 bg-orange-50 dark:bg-orange-950/20' 
                  : 'border-gray-200 dark:border-gray-700 hover:border-orange-300 dark:hover:border-orange-600'
              }`}>
                {plan.popular && (
                  <div className="absolute -top-3 left-1/2 transform -translate-x-1/2">
                    <span className="bg-orange-500 text-white px-3 py-1 rounded-full text-sm font-medium">
                      Most Popular
                    </span>
                  </div>
                )}
                
                <div className="text-center space-y-4">
                  <h4 className="text-2xl font-bold text-gray-900 dark:text-white">
                    {plan.name}
                  </h4>
                  <div className="space-y-1">
                    <span className="text-4xl font-bold text-gray-900 dark:text-white">
                      {plan.price}
                    </span>
                    <span className="text-gray-600 dark:text-gray-400">
                      /{plan.period}
                    </span>
                  </div>
                  
                  <ul className="space-y-3 text-left">
                    {plan.features.map((feature, featureIndex) => (
                      <li key={featureIndex} className="flex items-center gap-3">
                        <Check className="h-5 w-5 text-orange-500 flex-shrink-0" />
                        <span className="text-gray-700 dark:text-gray-300">
                          {feature}
                        </span>
                      </li>
                    ))}
                  </ul>
                  
                  <button className={`w-full py-3 px-6 rounded-lg font-semibold transition-colors ${
                    plan.popular
                      ? 'bg-orange-500 hover:bg-orange-600 text-white'
                      : 'bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700 text-gray-900 dark:text-white'
                  }`}>
                    {plan.name === 'Free' ? 'Get Started' : 'Choose Plan'}
                  </button>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Example Section */}
        <section className="py-16 border-t border-gray-200 dark:border-gray-700">
          <div className="text-center space-y-8">
            <div className="space-y-4">
              <h3 className="text-4xl font-bold text-gray-900 dark:text-white">
                Become a Storyteller
              </h3>
              <p className="text-lg text-gray-600 dark:text-gray-400 max-w-3xl mx-auto">
                Our AI-powered platform transforms your creative vision into professional storyboards. 
                Simply describe your scene, upload reference images, and watch as our advanced algorithms 
                generate cinematic-quality storyboards in minutes. Perfect for game developers, filmmakers, 
                and creative professionals who need to visualize their stories quickly and effectively.
              </p>
            </div>
            
            <div className="max-w-4xl mx-auto">
              <div className="aspect-video bg-gradient-to-br from-orange-100 to-orange-200 dark:from-orange-900/30 dark:to-orange-800/30 rounded-lg flex items-center justify-center">
                <div className="text-center space-y-4">
                  <Star className="h-16 w-16 text-orange-500 mx-auto" />
                  <p className="text-xl font-semibold text-gray-700 dark:text-gray-300">
                    Example Storyboard Coming Soon
                  </p>
                  <p className="text-gray-600 dark:text-gray-400">
                    See how your ideas come to life
                  </p>
                </div>
              </div>
            </div>
          </div>
        </section>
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