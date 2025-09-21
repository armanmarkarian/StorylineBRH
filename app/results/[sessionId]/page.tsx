'use client'

import React, { useState, useEffect } from 'react'
import { useParams, useRouter } from 'next/navigation'
import { ArrowLeft, Download, Share2, Film, Camera, Eye, Archive, FileText, Edit3, Save, X } from 'lucide-react'
import { ThemeToggle } from '@/components/ThemeToggle'

interface Panel {
  shot_type: string
  camera_angle: string
  description: string
}

interface StoryboardResult {
  prompt: string
  panels: Panel[]
  images: (string | null)[]
  reference_images: string[]
  session_id: string
  timestamp: string
}

export default function ResultsPage() {
  const params = useParams()
  const router = useRouter()
  const sessionId = params.sessionId as string
  
  const [result, setResult] = useState<StoryboardResult | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [exporting, setExporting] = useState(false)
  const [exportingPdf, setExportingPdf] = useState(false)
  const [editingPanel, setEditingPanel] = useState<number | null>(null)
  const [editingPanelData, setEditingPanelData] = useState<Panel | null>(null)
  const [regenerating, setRegenerating] = useState<number | null>(null)
  const [imageCache, setImageCache] = useState<{[key: string]: string}>({})

  useEffect(() => {
    if (sessionId) {
      fetchResults()
    }
  }, [sessionId])

  const fetchResults = async () => {
    try {
      const response = await fetch(`http://localhost:8000/api/results/${sessionId}`)
      if (!response.ok) {
        throw new Error('Failed to fetch results')
      }
      const data = await response.json()
      setResult(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load results')
    } finally {
      setLoading(false)
    }
  }

  const getImageUrl = (imagePath: string, panelIndex: number) => {
    // Add cache-busting parameter to ensure image refreshes after regeneration
    const cacheKey = `${imagePath}_${panelIndex}`
    const cacheBuster = imageCache[cacheKey] || Date.now()
    return `http://localhost:8000/api/image/${imagePath}?v=${cacheBuster}`
  }

  const downloadImage = async (imagePath: string, panelNumber: number) => {
    try {
      const response = await fetch(`http://localhost:8000/api/image/${imagePath}`)
      if (response.ok) {
        const blob = await response.blob()
        const url = window.URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `storyboard_panel_${panelNumber}.png`
        document.body.appendChild(a)
        a.click()
        window.URL.revokeObjectURL(url)
        document.body.removeChild(a)
      }
    } catch (err) {
      console.error('Error downloading image:', err)
    }
  }

  const exportStoryboard = async () => {
    if (!result) return
    
    setExporting(true)
    try {
      const response = await fetch(`http://localhost:8000/api/export/${sessionId}`)
      if (response.ok) {
        const blob = await response.blob()
        const url = window.URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `storyboard_${sessionId.slice(0, 8)}.zip`
        document.body.appendChild(a)
        a.click()
        window.URL.revokeObjectURL(url)
        document.body.removeChild(a)
      } else {
        const errorData = await response.json()
        alert(`Export failed: ${errorData.error || 'Unknown error'}`)
      }
    } catch (err) {
      console.error('Error exporting storyboard:', err)
      alert('Failed to export storyboard. Please try again.')
    } finally {
      setExporting(false)
    }
  }

  const exportStoryboardPdf = async () => {
    if (!result) return
    
    setExportingPdf(true)
    try {
      const response = await fetch(`http://localhost:8000/api/export-pdf/${sessionId}`)
      if (response.ok) {
        const blob = await response.blob()
        const url = window.URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `storyboard_${sessionId.slice(0, 8)}.pdf`
        document.body.appendChild(a)
        a.click()
        window.URL.revokeObjectURL(url)
        document.body.removeChild(a)
      } else {
        const errorData = await response.json()
        alert(`PDF export failed: ${errorData.error || 'Unknown error'}`)
      }
    } catch (err) {
      console.error('Error exporting PDF:', err)
      alert('Failed to export PDF. Please try again.')
    } finally {
      setExportingPdf(false)
    }
  }

  const startEditing = (panelIndex: number) => {
    if (!result) return
    setEditingPanel(panelIndex)
    setEditingPanelData({ ...result.panels[panelIndex] })
  }

  const cancelEditing = () => {
    setEditingPanel(null)
    setEditingPanelData(null)
  }

  const savePanel = async (panelIndex: number) => {
    if (!result || !editingPanelData) return
    
    setRegenerating(panelIndex)
    try {
      const response = await fetch(`http://localhost:8000/api/regenerate-panel/${sessionId}/${panelIndex}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          panel: editingPanelData
        })
      })
      
      if (response.ok) {
        const data = await response.json()
        // Update the result with the new panel data and image
        const updatedResult = { ...result }
        updatedResult.panels[panelIndex] = data.panel
        if (data.image_path) {
          updatedResult.images[panelIndex] = data.image_path
          // Update cache to force image refresh
          const cacheKey = `${data.image_path}_${panelIndex}`
          setImageCache(prev => ({ ...prev, [cacheKey]: Date.now() }))
        }
        setResult(updatedResult)
        setEditingPanel(null)
        setEditingPanelData(null)
      } else {
        const errorData = await response.json()
        alert(`Failed to regenerate panel: ${errorData.error || 'Unknown error'}`)
      }
    } catch (err) {
      console.error('Error regenerating panel:', err)
      alert('Failed to regenerate panel. Please try again.')
    } finally {
      setRegenerating(null)
    }
  }

  const shareResults = () => {
    if (navigator.share && result) {
      navigator.share({
        title: 'My Storyboard',
        text: `Check out my storyboard: ${result.prompt}`,
        url: window.location.href
      })
    } else {
      // Fallback: copy URL to clipboard
      navigator.clipboard.writeText(window.location.href)
      alert('Link copied to clipboard!')
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-white dark:bg-gray-900 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-orange-500 mx-auto"></div>
          <p className="mt-4 text-gray-600 dark:text-gray-400">Loading your storyboard...</p>
        </div>
      </div>
    )
  }

  if (error || !result) {
    return (
      <div className="min-h-screen bg-white dark:bg-gray-900 flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white mb-4">
            Storyboard Not Found
          </h1>
          <p className="text-gray-600 dark:text-gray-400 mb-6">
            {error || 'The requested storyboard could not be found.'}
          </p>
          <button
            onClick={() => router.push('/')}
            className="inline-flex items-center gap-2 px-6 py-3 bg-orange-500 hover:bg-orange-600 text-white font-semibold rounded-lg transition-colors"
          >
            <ArrowLeft className="h-5 w-5" />
            Back to Generator
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-white dark:bg-gray-900">
      {/* Header */}
      <header className="border-b border-gray-200 dark:border-gray-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <button
              onClick={() => router.push('/')}
              className="inline-flex items-center gap-2 text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white transition-colors"
            >
              <ArrowLeft className="h-5 w-5" />
              Back to Generator
            </button>
            <div className="flex items-center gap-4">
              <button
                onClick={exportStoryboardPdf}
                disabled={exportingPdf}
                className="inline-flex items-center gap-2 px-4 py-2 bg-red-500 hover:bg-red-600 disabled:bg-gray-400 disabled:cursor-not-allowed text-white rounded-lg transition-colors"
              >
                {exportingPdf ? (
                  <>
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                    Exporting PDF...
                  </>
                ) : (
                  <>
                    <FileText className="h-4 w-4" />
                    Export PDF
                  </>
                )}
              </button>
              <button
                onClick={exportStoryboard}
                disabled={exporting}
                className="inline-flex items-center gap-2 px-4 py-2 bg-green-500 hover:bg-green-600 disabled:bg-gray-400 disabled:cursor-not-allowed text-white rounded-lg transition-colors"
              >
                {exporting ? (
                  <>
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                    Exporting...
                  </>
                ) : (
                  <>
                    <Archive className="h-4 w-4" />
                    Export ZIP
                  </>
                )}
              </button>
              <button
                onClick={shareResults}
                className="inline-flex items-center gap-2 px-4 py-2 bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300 rounded-lg transition-colors"
              >
                <Share2 className="h-4 w-4" />
                Share
              </button>
              <ThemeToggle />
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="space-y-8">
          {/* Storyboard Header */}
          <div className="text-center space-y-4">
            <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
              Your Storyboard
            </h1>
            <p className="text-lg text-gray-600 dark:text-gray-400 max-w-3xl mx-auto">
              {result.prompt}
            </p>
            <div className="flex justify-center gap-6 text-sm text-gray-500 dark:text-gray-400">
              <div className="flex items-center gap-1">
                <Film className="h-4 w-4" />
                {result.panels.length} panels
              </div>
              <div className="flex items-center gap-1">
                <Camera className="h-4 w-4" />
                {result.images.filter(img => img).length} images generated
              </div>
              {result.reference_images.length > 0 && (
                <div className="flex items-center gap-1">
                  <Eye className="h-4 w-4" />
                  {result.reference_images.length} reference images
                </div>
              )}
            </div>
          </div>

          {/* Storyboard Panels */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {result.panels.map((panel, index) => (
              <div key={index} className="space-y-4">
                <div className="text-center">
                  <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
                    Panel {index + 1}
                  </h3>
                  <div className="flex justify-center gap-4 text-sm text-gray-500 dark:text-gray-400">
                    <span>{panel.shot_type}</span>
                    <span>•</span>
                    <span>{panel.camera_angle}</span>
                  </div>
                </div>

                {/* Image */}
                <div className="relative group">
                  {result.images[index] ? (
                    <div className="aspect-[4/3] rounded-lg overflow-hidden bg-gray-100 dark:bg-gray-800">
                      <img
                        src={getImageUrl(result.images[index]!, index)}
                        alt={`Panel ${index + 1}`}
                        className="w-full h-full object-cover"
                        key={`${result.images[index]}_${index}_${imageCache[`${result.images[index]}_${index}`] || ''}`}
                      />
                    </div>
                  ) : (
                    <div className="aspect-[4/3] rounded-lg bg-gray-100 dark:bg-gray-800 flex items-center justify-center">
                      <div className="text-center text-gray-500 dark:text-gray-400">
                        <Camera className="h-12 w-12 mx-auto mb-2 opacity-50" />
                        <p>Image not generated</p>
                      </div>
                    </div>
                  )}
                  
                  <div className="absolute top-2 right-2 flex gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                    {result.images[index] && (
                      <button
                        onClick={() => downloadImage(result.images[index]!, index + 1)}
                        className="bg-black/50 hover:bg-black/70 text-white p-2 rounded-lg"
                      >
                        <Download className="h-4 w-4" />
                      </button>
                    )}
                    <button
                      onClick={() => startEditing(index)}
                      className="bg-blue-500/80 hover:bg-blue-600/80 text-white p-2 rounded-lg"
                    >
                      <Edit3 className="h-4 w-4" />
                    </button>
                  </div>
                </div>

                {/* Description */}
                <div className="p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
                  {editingPanel === index ? (
                    <div className="space-y-3">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                          Shot Type
                        </label>
                        <input
                          type="text"
                          value={editingPanelData?.shot_type || ''}
                          onChange={(e) => setEditingPanelData(prev => prev ? { ...prev, shot_type: e.target.value } : null)}
                          className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                          Camera Angle
                        </label>
                        <input
                          type="text"
                          value={editingPanelData?.camera_angle || ''}
                          onChange={(e) => setEditingPanelData(prev => prev ? { ...prev, camera_angle: e.target.value } : null)}
                          className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                          Description
                        </label>
                        <textarea
                          value={editingPanelData?.description || ''}
                          onChange={(e) => setEditingPanelData(prev => prev ? { ...prev, description: e.target.value } : null)}
                          rows={3}
                          className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                        />
                      </div>
                      <div className="flex gap-2">
                        <button
                          onClick={() => savePanel(index)}
                          disabled={regenerating === index}
                          className="flex items-center gap-2 px-3 py-2 bg-green-500 hover:bg-green-600 disabled:bg-gray-400 disabled:cursor-not-allowed text-white rounded-md transition-colors"
                        >
                          {regenerating === index ? (
                            <>
                              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                              Regenerating...
                            </>
                          ) : (
                            <>
                              <Save className="h-4 w-4" />
                              Save & Regenerate
                            </>
                          )}
                        </button>
                        <button
                          onClick={cancelEditing}
                          className="flex items-center gap-2 px-3 py-2 bg-gray-500 hover:bg-gray-600 text-white rounded-md transition-colors"
                        >
                          <X className="h-4 w-4" />
                          Cancel
                        </button>
                      </div>
                    </div>
                  ) : (
                    <p className="text-sm text-gray-700 dark:text-gray-300">
                      {panel.description}
                    </p>
                  )}
                </div>
              </div>
            ))}
          </div>

          {/* Actions */}
          <div className="flex justify-center gap-4 pt-8">
            <button
              onClick={exportStoryboardPdf}
              disabled={exportingPdf}
              className="inline-flex items-center gap-2 px-6 py-3 bg-red-500 hover:bg-red-600 disabled:bg-gray-400 disabled:cursor-not-allowed text-white font-semibold rounded-lg transition-colors"
            >
              {exportingPdf ? (
                <>
                  <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                  Exporting PDF...
                </>
              ) : (
                <>
                  <FileText className="h-5 w-5" />
                  Export as PDF
                </>
              )}
            </button>
            <button
              onClick={exportStoryboard}
              disabled={exporting}
              className="inline-flex items-center gap-2 px-6 py-3 bg-green-500 hover:bg-green-600 disabled:bg-gray-400 disabled:cursor-not-allowed text-white font-semibold rounded-lg transition-colors"
            >
              {exporting ? (
                <>
                  <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                  Exporting...
                </>
              ) : (
                <>
                  <Archive className="h-5 w-5" />
                  Export as ZIP
                </>
              )}
            </button>
            <button
              onClick={() => router.push('/')}
              className="inline-flex items-center gap-2 px-6 py-3 bg-orange-500 hover:bg-orange-600 text-white font-semibold rounded-lg transition-colors"
            >
              <Film className="h-5 w-5" />
              Create Another Storyboard
            </button>
          </div>
        </div>
      </main>
    </div>
  )
}
