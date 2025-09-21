'use client'

import React from 'react'
import { Film } from 'lucide-react'

interface SceneSelectorProps {
  selectedScenes: number
  onScenesChange: (scenes: number) => void
  disabled?: boolean
}

const sceneOptions = [
  { value: 4, label: '4 Scenes', description: 'Quick storyboard' },
  { value: 8, label: '8 Scenes', description: 'Standard storyboard' },
  { value: 12, label: '12 Scenes', description: 'Detailed storyboard' },
]

export function SceneSelector({ selectedScenes, onScenesChange, disabled = false }: SceneSelectorProps) {
  return (
    <div className="space-y-4">
      <div className="flex items-center gap-2">
        <Film className="h-5 w-5 text-orange-500" />
        <h3 className="text-lg font-semibold">Number of Scenes</h3>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {sceneOptions.map((option) => (
          <button
            key={option.value}
            onClick={() => !disabled && onScenesChange(option.value)}
            disabled={disabled}
            className={`p-4 rounded-lg border-2 transition-all text-left ${
              disabled
                ? 'border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800 opacity-50 cursor-not-allowed'
                : selectedScenes === option.value
                ? 'border-orange-500 bg-orange-50 dark:bg-orange-950/20'
                : 'border-gray-200 dark:border-gray-700 hover:border-orange-300 dark:hover:border-orange-600'
            }`}
          >
            <div className={`font-medium ${disabled ? 'text-gray-400' : 'text-gray-900 dark:text-gray-100'}`}>
              {option.label}
            </div>
            <div className={`text-sm ${disabled ? 'text-gray-400' : 'text-gray-500 dark:text-gray-400'}`}>
              {option.description}
            </div>
            {selectedScenes === option.value && !disabled && (
              <div className="mt-2 text-xs text-orange-600 dark:text-orange-400 font-medium">
                Selected
              </div>
            )}
          </button>
        ))}
      </div>
    </div>
  )
}
