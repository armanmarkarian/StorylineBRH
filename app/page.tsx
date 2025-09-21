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
      title: "Upload character and scene assets",
      description: "Start your workflow by uploading your character designs, sprites, textures, or environmental samples. Instantly see your assets readied for storyboard generation.",
      image: "images/example_charactermodel.png"
    },
    {
      title: "Prompt and generate storyboards",
      description: "Enter a text prompt to describe the scene. Our AI creates 4, 8, or 12 cinematic storyboard images in a node-based open layout, each with a two-sentence caption: first provides camera/technical details, second describes the shot.",
      image: "images/panel_6.png"
    },
    {
      title: "Edit, reorder, and export",
      description: "Easily re-prompt to revise individual images, rearrange storyboards for alternative flows, and export your work as JPEG or PNG. Tailored for rapid iteration.",
      image: "images/panel_2.png"
    }
  ]

  const featureIcons = [
    { icon: Upload, label: "Asset upload" },
    { icon: Zap, label: "Rapid AI" },
    { icon: Layers, label: "Node-based UI" },
    { icon: Download, label: "Export all" }
  ]

  const pricingPlans = [
    {
      name: "Free",
      price: "$0",
      period: "forever",
      features: [
        "Unlimited in-app use",
        "No exports",
        "Try the workflow"
      ],
      popular: false,
      buttonText: "Start Your Story"
    },
    {
      name: "Personal",
      price: "$12",
      period: "month",
      features: [
        "100 exports/month",
        "Unlimited generations",
        "Personal projects"
      ],
      popular: true,
      buttonText: "Upgrade"
    },
    {
      name: "Professional",
      price: "$36",
      period: "month",
      features: [
        "Small business teams",
        "Faster ideation",
        "Unlimited generations"
      ],
      popular: false,
      buttonText: "Upgrade Harder"
    }
  ];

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
                Storyline
              </h1>
            </div>
            <div className="flex items-center gap-3">
              <button className="px-4 py-2 text-sm font-medium text-gray-700 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white transition-colors">
                Try
              </button>
              <button className="px-4 py-2 text-sm font-medium text-gray-700 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white transition-colors">
                Us
              </button>
              <button className="px-4 py-2 text-sm font-medium bg-gray-900 dark:bg-white text-white dark:text-gray-900 rounded-lg hover:bg-gray-800 dark:hover:bg-gray-100 transition-colors">
                Sign Up
              </button>
              <ThemeToggle />
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Hero Section */}
        <section className="py-16 space-y-8">
          <div className="space-y-6">
            <h1 className="text-6xl md:text-7xl font-bold text-gray-900 dark:text-white">
              Storyline<sup className="text-4xl md:text-5xl">®</sup>
            </h1>
            <h2 className="text-2xl md:text-3xl font-semibold text-gray-800 dark:text-gray-200">
              Create. Direct. Iterate.
            </h2>
            <p className="text-lg text-gray-500 dark:text-gray-400 max-w-2xl">
              Storyboarding powered by AI, built for game design.
            </p>
          </div>
        </section>

        {/* Main Content Area */}
        <section className="py-16">
          <div className="bg-gray-100 dark:bg-gray-800 rounded-lg p-12 min-h-[400px] flex items-center justify-center">
            <div className="text-center space-y-8">
              {/* Geometric Logo Placeholder */}
              <div className="flex justify-center space-x-4">
                <div className="w-32 h-32 bg-white dark:bg-gray-700 rounded-lg flex items-center justify-center">
                  <div className="w-8 h-8 bg-gray-300 dark:bg-gray-500 rounded"></div>
                </div>
                <div className="w-32 h-32 bg-white dark:bg-gray-700 rounded-full flex items-center justify-center">
                  <div className="w-8 h-8 bg-gray-300 dark:bg-gray-500 rounded-full"></div>
                </div>
                <div className="w-32 h-32 bg-white dark:bg-gray-700 rounded-lg flex items-center justify-center">
                  <div className="w-8 h-8 bg-gray-300 dark:bg-gray-500 transform rotate-45"></div>
                </div>
              </div>
              
              {/* Storyboard Prompt Section */}
              <div className="max-w-2xl mx-auto space-y-6">
                <h3 className="text-2xl font-bold text-gray-900 dark:text-white">
                  Tell Your Tale
                </h3>

                {/* Error Message */}
                {error && (
                  <div className="bg-red-50 dark:bg-red-950/20 border border-red-200 dark:border-red-800 rounded-lg p-4">
                    <p className="text-red-800 dark:text-red-200 text-sm">{error}</p>
                  </div>
                )}

                {/* Storyboard Prompt */}
                <div className="space-y-4">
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
              </div>
            </div>
          </div>
        </section>

        {/* Features Grid */}
        <section className="py-16">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-12">
            {features.map((feature, index) => (
              <div key={index} className="space-y-6">
                <div className="space-y-4">
                  <h4 className="text-xl font-bold text-gray-900 dark:text-white">
                    {feature.title}
                  </h4>
                  <p className="text-gray-600 dark:text-gray-400 leading-relaxed">
                    {feature.description}
                  </p>
                </div>
                <div className="bg-gray-100 dark:bg-gray-800 rounded-lg p-8 min-h-[200px] flex items-center justify-center">
                  <div className="text-6xl">{feature.image.startsWith("images/") ? <img src={feature.image} alt={feature.title} className="w-32 h-32 object-cover rounded-lg" /> : feature.image}</div>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Feature Icons Row */}
        <section className="py-16 border-t border-gray-200 dark:border-gray-700">
          <div className="flex flex-wrap justify-center items-center gap-8 md:gap-12">
            {featureIcons.map((item, index) => (
              <div key={index} className="flex flex-col items-center space-y-2">
                <div className="p-3 bg-gray-100 dark:bg-gray-800 rounded-lg">
                  <item.icon className="h-6 w-6 text-gray-600 dark:text-gray-400" />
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
              Pricing
            </h3>
            <p className="text-lg text-gray-600 dark:text-gray-400">
              Pick your plan.
            </p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-4xl mx-auto">
            {pricingPlans.map((plan, index) => (
              <div key={index} className={`relative p-8 rounded-lg border transition-all ${
                plan.popular 
                  ? 'border-orange-500 bg-orange-50 dark:bg-orange-950/20' 
                  : 'border-gray-200 dark:border-gray-700 hover:border-orange-300 dark:hover:border-orange-600'
              }`}>
                <div className="text-center space-y-6">
                  <h4 className="text-lg font-medium text-gray-600 dark:text-gray-400">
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
                      : 'bg-gray-900 dark:bg-white text-white dark:text-gray-900 hover:bg-gray-800 dark:hover:bg-gray-100'
                  }`}>
                    {plan.buttonText}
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
                Upload your character, sprite, and environment assets and enter creative prompts. Storyline generates detailed storyboard images featuring a camera setup, a technical note, and a scene description. Our workflow offers full creative control through editing, reordering, and exporting.
              </p>
            </div>
            
            <div className="max-w-4xl mx-auto">
              <div className="aspect-video bg-gray-100 dark:bg-gray-800 rounded-lg flex items-center justify-center">
                <div className="text-center space-y-4">
                  <Star className="h-16 w-16 text-gray-400 mx-auto" />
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
          <div className="flex justify-between items-center">
            <div className="flex items-center gap-3">
              <div className="flex space-x-2">
                <div className="w-8 h-8 bg-gray-300 dark:bg-gray-600 rounded"></div>
                <div className="w-8 h-8 bg-gray-300 dark:bg-gray-600 rounded-full"></div>
                <div className="w-8 h-8 bg-gray-300 dark:bg-gray-600 rounded transform rotate-45"></div>
              </div>
            </div>
            <div className="flex space-x-8">
              <div className="space-y-2">
                <h4 className="font-semibold text-gray-900 dark:text-white">Product</h4>
                <div className="space-y-1 text-sm text-gray-600 dark:text-gray-400">
                  <div>Features</div>
                  <div>How It Works</div>
                  <div>Pricing</div>
                </div>
              </div>
              <div className="space-y-2">
                <h4 className="font-semibold text-gray-900 dark:text-white">Company</h4>
                <div className="space-y-1 text-sm text-gray-600 dark:text-gray-400">
                  <div>About</div>
                  <div>Blog</div>
                  <div>Contact</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </footer>
    </div>
  )
}