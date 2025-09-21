'use client'

import React, { useCallback, useState } from 'react'
import { Upload, X, Image as ImageIcon } from 'lucide-react'

interface ImageUploadProps {
  onImagesChange: (images: File[]) => void
  maxImages?: number
  disabled?: boolean
}

export function ImageUpload({ onImagesChange, maxImages = 5, disabled = false }: ImageUploadProps) {
  const [images, setImages] = useState<File[]>([])
  const [dragActive, setDragActive] = useState(false)

  const handleDrag = useCallback((e: React.DragEvent) => {
    if (disabled) return
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }, [disabled])

  const handleDrop = useCallback((e: React.DragEvent) => {
    if (disabled) return
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const newFiles = Array.from(e.dataTransfer.files).filter(file => 
        file.type.startsWith('image/') && images.length + 1 <= maxImages
      )
      const updatedImages = [...images, ...newFiles].slice(0, maxImages)
      setImages(updatedImages)
      onImagesChange(updatedImages)
    }
  }, [images, maxImages, onImagesChange, disabled])

  const handleFileInput = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    if (disabled) return
    if (e.target.files) {
      const newFiles = Array.from(e.target.files).filter(file => 
        file.type.startsWith('image/') && images.length + 1 <= maxImages
      )
      const updatedImages = [...images, ...newFiles].slice(0, maxImages)
      setImages(updatedImages)
      onImagesChange(updatedImages)
    }
  }, [images, maxImages, onImagesChange, disabled])

  const removeImage = useCallback((index: number) => {
    if (disabled) return
    const updatedImages = images.filter((_, i) => i !== index)
    setImages(updatedImages)
    onImagesChange(updatedImages)
  }, [images, onImagesChange, disabled])

  return (
    <div className="space-y-4">
      <div
        className={`relative border-2 border-dashed rounded-lg p-6 transition-colors ${
          disabled
            ? 'border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800 opacity-50'
            : dragActive
            ? 'border-orange-500 bg-orange-50 dark:bg-orange-950/20'
            : 'border-gray-300 dark:border-gray-600 hover:border-orange-400'
        }`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
      >
        <input
          type="file"
          multiple
          accept="image/*"
          onChange={handleFileInput}
          className="absolute inset-0 w-full h-full opacity-0 cursor-pointer disabled:cursor-not-allowed"
          disabled={disabled || images.length >= maxImages}
        />
        <div className="text-center">
          <Upload className={`mx-auto h-12 w-12 ${disabled ? 'text-gray-300' : 'text-gray-400'}`} />
          <div className="mt-4">
            <p className={`text-sm ${disabled ? 'text-gray-400' : 'text-gray-600 dark:text-gray-400'}`}>
              <span className={`font-medium ${disabled ? 'text-gray-400' : 'text-orange-600 dark:text-orange-400'}`}>
                {disabled ? 'Upload disabled' : 'Click to upload'}
              </span>{' '}
              {!disabled && 'or drag and drop'}
            </p>
            <p className="text-xs text-gray-500 dark:text-gray-500">
              PNG, JPG, GIF up to 10MB each
            </p>
            <p className="text-xs text-gray-500 dark:text-gray-500">
              {images.length}/{maxImages} images
            </p>
          </div>
        </div>
      </div>

      {images.length > 0 && (
        <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
          {images.map((image, index) => (
            <div key={index} className="relative group">
              <div className="aspect-square rounded-lg overflow-hidden bg-gray-100 dark:bg-gray-800">
                <img
                  src={URL.createObjectURL(image)}
                  alt={`Reference ${index + 1}`}
                  className="w-full h-full object-cover"
                />
              </div>
              {!disabled && (
                <button
                  onClick={() => removeImage(index)}
                  className="absolute -top-2 -right-2 bg-red-500 text-white rounded-full p-1 opacity-0 group-hover:opacity-100 transition-opacity"
                >
                  <X className="h-4 w-4" />
                </button>
              )}
              <p className="text-xs text-gray-500 dark:text-gray-400 mt-1 truncate">
                {image.name}
              </p>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
