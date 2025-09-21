# Storyboard Generator - Full Stack Integration

This project combines a Python backend with a Next.js frontend to create a complete storyboard generation application.

## 🏗️ Architecture

- **Backend**: Flask API (Python) - Handles storyboard generation using Gemini 2.5 Flash Image Preview
- **Frontend**: Next.js (TypeScript) - User interface for input and results display
- **AI**: Google Gemini API for text expansion and image generation

## 🚀 Quick Start

### Option 1: Use the Development Script
```bash
./start_dev.sh
```

This will start both the backend (port 8000) and frontend (port 3000) automatically.

### Option 2: Manual Setup

#### 1. Backend Setup
```bash
# Install Python dependencies
pip install -r requirements.txt

# Set your Gemini API key
export GEMINI_API_KEY="your-api-key-here"

# Start the backend
python backend_api.py
```

#### 2. Frontend Setup
```bash
# Install Node.js dependencies
npm install

# Start the frontend
npm run dev
```

## 📁 Project Structure

```
StorylineHackathon/
├── backend_api.py              # Flask API server
├── storyboard_generator.py     # Core storyboard generation logic
├── app/                        # Next.js frontend
│   ├── page.tsx               # Main input page
│   └── results/[sessionId]/   # Results display page
├── components/                 # React components
│   ├── ImageUpload.tsx        # File upload component
│   ├── SceneSelector.tsx      # Scene count selector
│   └── ThemeToggle.tsx        # Dark/light mode toggle
├── uploads/                    # Uploaded reference images
├── storyboard_images/          # Generated storyboard images
└── storyboard_results/         # JSON results storage
```

## 🔧 API Endpoints

### POST /api/generate
Generates a new storyboard.

**Request:**
- `prompt` (string): Storyboard description
- `num_panels` (number): Number of panels (4, 8, or 12)
- `reference_images` (files): Optional reference images

**Response:**
```json
{
  "success": true,
  "session_id": "uuid",
  "message": "Storyboard generated successfully",
  "panels_count": 4,
  "images_count": 4
}
```

### GET /api/results/{session_id}
Retrieves storyboard results.

**Response:**
```json
{
  "prompt": "Story description",
  "panels": [...],
  "images": [...],
  "reference_images": [...],
  "session_id": "uuid",
  "timestamp": "2024-01-01T00:00:00"
}
```

### GET /api/image/{path}
Serves generated images.

## 🎨 Frontend Features

- **Prompt Input**: Text area for storyboard description
- **Reference Images**: Drag & drop file upload (up to 5 images)
- **Scene Selection**: Choose 4, 8, or 12 panels
- **Results Display**: Grid layout showing panels with images and descriptions
- **Download**: Individual image download functionality
- **Share**: Share results via native sharing or copy link
- **Dark Mode**: Toggle between light and dark themes

## 🔄 User Flow

1. **Input Page** (`/`):
   - User enters storyboard prompt
   - Optionally uploads reference images
   - Selects number of scenes
   - Clicks "Generate Storyboard"

2. **Processing**:
   - Frontend sends data to backend API
   - Backend generates storyboard using Gemini
   - Results are saved with unique session ID

3. **Results Page** (`/results/{sessionId}`):
   - Displays generated panels with images
   - Shows shot types and camera angles
   - Allows downloading individual images
   - Provides sharing functionality

## 🛠️ Development

### Backend Development
- Modify `backend_api.py` for API changes
- Update `storyboard_generator.py` for generation logic
- Test with: `curl -X POST http://localhost:8000/api/health`

### Frontend Development
- Modify components in `components/` directory
- Update pages in `app/` directory
- Hot reload available with `npm run dev`

## 🔧 Configuration

### Environment Variables
- `GEMINI_API_KEY`: Your Google Gemini API key (required)

### File Upload Limits
- Maximum 5 reference images
- Supported formats: PNG, JPG, JPEG, GIF, WEBP
- Maximum 10MB per file

## 🐛 Troubleshooting

### Backend Issues
- Check if `GEMINI_API_KEY` is set
- Verify Python dependencies are installed
- Check Flask server logs for errors

### Frontend Issues
- Ensure backend is running on port 8000
- Check browser console for API errors
- Verify CORS is enabled in backend

### Integration Issues
- Make sure both servers are running
- Check network connectivity between frontend and backend
- Verify API endpoints are accessible

## 📝 Notes

- Generated images are stored in `storyboard_images/` directory
- Results are cached in `storyboard_results/` directory
- Session IDs are used to track and retrieve results
- The application supports both light and dark themes

## 📦 Export Feature

The application now includes a comprehensive export feature that allows users to download their complete storyboard as a ZIP file.

### Export Contents

The exported ZIP file includes:

1. **All Generated Images**: Individual PNG files for each panel (e.g., `panel_1.png`, `panel_2.png`)
2. **Storyboard Captions**: A text file (`storyboard_captions.txt`) containing:
   - Original prompt
   - Generation timestamp
   - Panel count
   - Detailed descriptions for each panel including shot type, camera angle, and description
3. **Reference Images Info**: A text file (`reference_images_info.txt`) listing all reference images used

### How to Use Export

1. **From Results Page**: Click the "Export ZIP" button in the header or the "Export Storyboard (ZIP)" button at the bottom
2. **Download**: The browser will automatically download a ZIP file with a descriptive filename
3. **Extract**: Unzip the file to access all images and text files

### Export API Endpoint

**GET** `/api/export/{session_id}`

Returns a ZIP file containing all storyboard assets.

**Response**: Binary ZIP file with appropriate headers for download

### Example Export Structure

```
storyboard_My_Amazing_Story_12345678.zip
├── panel_1.png
├── panel_2.png
├── panel_3.png
├── panel_4.png
├── storyboard_captions.txt
└── reference_images_info.txt
```

### Export Features

- **Smart Naming**: ZIP files are named based on the storyboard prompt and session ID
- **Complete Assets**: Includes all generated images and metadata
- **Text Documentation**: Comprehensive text files with all panel information
- **Reference Tracking**: Lists all reference images used in generation
- **Error Handling**: Graceful handling of missing images or failed generations

## 📄 PDF Export Feature

The application now includes professional PDF export functionality that creates a beautifully formatted storyboard document ready for presentation.

### PDF Export Features

The PDF export creates a professional storyboard document with:

1. **Title Page**: 
   - Storyboard title
   - Original prompt
   - Generation metadata (date, panel count, images generated)
   - Reference images information

2. **Panel Pages**: Each panel includes:
   - Panel number and shot information (shot type, camera angle)
   - High-quality image (properly sized to fit page)
   - Detailed description text
   - Professional typography and layout

3. **Professional Layout**:
   - A4 page size for standard printing
   - Clean typography with custom styles
   - Proper spacing and margins
   - Color-coded headers and sections

### How to Use PDF Export

1. **From Results Page**: Click the red "Export PDF" button in the header or the "Export as PDF" button at the bottom
2. **Download**: The browser will automatically download a PDF file with a descriptive filename
3. **View/Print**: Open the PDF in any PDF viewer or print directly

### PDF Export API Endpoint

**GET** `/api/export-pdf/{session_id}`

Returns a professionally formatted PDF document containing the complete storyboard.

**Response**: Binary PDF file with appropriate headers for download

### PDF vs ZIP Export

| Feature | PDF Export | ZIP Export |
|---------|------------|------------|
| **Format** | Single PDF document | Multiple files in ZIP |
| **Use Case** | Presentation, printing, sharing | Individual assets, editing |
| **Layout** | Professional storyboard layout | Raw files |
| **Images** | Embedded in document | Separate PNG files |
| **Text** | Formatted in document | Plain text file |
| **Best For** | Client presentations, portfolios | Asset management, editing |

### PDF Features

- **Smart Image Sizing**: Images are automatically resized to fit the page while maintaining aspect ratio
- **Professional Typography**: Custom fonts and styling for headers, descriptions, and metadata
- **Error Handling**: Graceful handling of missing images with placeholder text
- **Metadata**: Complete generation information and reference image tracking
- **Print-Ready**: Optimized for both screen viewing and printing

### Example PDF Structure

```
Page 1: Title Page
├── "STORYBOARD" header
├── Original prompt
├── Generation date and time
├── Panel count and image statistics
└── Reference images list

Page 2+: Panel Pages
├── Panel number and shot details
├── High-quality embedded image
└── Detailed description text
```

The PDF export is perfect for:
- **Client presentations**
- **Portfolio submissions**
- **Print materials**
- **Professional sharing**
- **Archival purposes**

## ✏️ Panel Editing Feature

The application now includes comprehensive panel editing functionality that allows users to modify individual panel captions and regenerate specific images.

### Edit Features

Users can now:

1. **Edit Panel Details**: Modify shot type, camera angle, and description for any panel
2. **Regenerate Images**: Generate new images based on updated panel descriptions
3. **Maintain Consistency**: Use the same reference images and consistency prompts
4. **Real-time Updates**: See changes immediately in the interface

### How to Edit Panels

1. **Start Editing**: Click the blue edit button (pencil icon) on any panel
2. **Modify Details**: Update shot type, camera angle, or description in the form
3. **Save & Regenerate**: Click "Save & Regenerate" to update the panel and generate a new image
4. **Cancel**: Click "Cancel" to discard changes

### Edit API Endpoint

**POST** `/api/regenerate-panel/{session_id}/{panel_index}`

Regenerates a specific panel with updated information.

**Request Body**:
```json
{
  "panel": {
    "shot_type": "Close-up",
    "camera_angle": "Low angle",
    "description": "Updated description for the panel"
  }
}
```

**Response**:
```json
{
  "success": true,
  "message": "Panel 1 regenerated successfully",
  "panel": { /* updated panel data */ },
  "image_path": "storyboard_images/panel_1.png"
}
```

### Edit Features

- **Individual Panel Editing**: Edit one panel at a time without affecting others
- **Form Validation**: Ensures all required fields are filled
- **Loading States**: Visual feedback during image regeneration
- **Error Handling**: Graceful handling of regeneration failures
- **Reference Image Consistency**: Uses the same reference images as the original generation
- **Enhanced Retry Logic**: Same robust retry system as initial generation

### User Experience

- **Intuitive Interface**: Edit button appears on hover over each panel
- **Inline Editing**: Edit forms appear directly in the panel
- **Visual Feedback**: Loading spinners and success/error messages
- **Non-destructive**: Original data is preserved until saved
- **Responsive Design**: Works on all screen sizes

### Technical Implementation

- **Backend**: New endpoint for single panel regeneration
- **Frontend**: React state management for editing mode
- **Image Generation**: Uses the same enhanced retry logic as initial generation
- **Data Persistence**: Updates are saved to the session file
- **Error Recovery**: Graceful handling of API failures

### Use Cases

- **Fine-tuning**: Adjust specific panels that don't match your vision
- **Iterative Improvement**: Refine storyboards based on feedback
- **A/B Testing**: Generate multiple versions of the same panel
- **Content Updates**: Modify panels to reflect story changes
- **Quality Control**: Regenerate panels that failed initially

The edit feature makes the storyboard generator much more flexible and user-friendly, allowing for iterative refinement of individual panels without regenerating the entire storyboard.

## 🎯 Enhanced Consistency Editing

The panel editing feature has been significantly enhanced to maintain maximum visual consistency when making changes.

### Consistency Preservation Features

When editing a panel, the system now:

1. **Compares Original vs. Updated**: Analyzes what specifically changed between the original and edited panel
2. **Targeted Modifications**: Only modifies the elements that were actually changed
3. **Preserves Unchanged Elements**: Keeps characters, environment, lighting, composition, and art style exactly the same
4. **Smart Prompting**: Creates targeted prompts that emphasize preserving unchanged elements

### How Consistency Works

#### **Change Detection**
The system automatically detects what changed:
- **Shot Type**: "Change shot type from 'Medium Shot' to 'Close-up'"
- **Camera Angle**: "Change camera angle from 'Eye-level' to 'Low angle'"
- **Description**: "Update the visual description as specified"

#### **Targeted Prompts**
Instead of regenerating everything, the system creates prompts like:
```
"IMPORTANT: Only modify these specific elements: Change shot type from 'Medium Shot' to 'Close-up'. 
Keep everything else exactly the same as the original image - same characters, same environment, 
same lighting, same composition, same art style. Only change what was specifically requested."
```

#### **Enhanced Generation Settings**
- **Lower Temperature**: Reduced from 0.7 to 0.3 for more consistent results
- **Consistency Instructions**: Explicit instructions to preserve unchanged elements
- **Reference Image Usage**: Maintains the same reference images for consistency

### Image Refresh System

The frontend now includes a robust image refresh system:

1. **Cache Busting**: Adds timestamp parameters to image URLs
2. **Automatic Refresh**: Images automatically refresh after regeneration
3. **Visual Feedback**: Users see the new image immediately
4. **State Management**: Proper React state management for image updates

### Technical Implementation

#### **Backend Changes**
- **Original Panel Comparison**: Passes original panel data to generation function
- **Enhanced Prompting**: Creates targeted prompts based on detected changes
- **Consistency Preservation**: Explicit instructions to maintain unchanged elements

#### **Frontend Changes**
- **Image Cache Management**: Tracks image versions with timestamps
- **Automatic Refresh**: Forces image refresh after successful regeneration
- **State Updates**: Properly updates both panel data and image references

### User Experience

- **Seamless Editing**: Edit any field and see targeted changes
- **Visual Consistency**: Unchanged elements remain exactly the same
- **Immediate Feedback**: New images appear instantly after regeneration
- **Intuitive Interface**: Same easy-to-use editing interface

### Example Scenarios

#### **Scenario 1: Change Shot Type Only**
- **Original**: "Medium Shot, Eye-level, Two knights standing"
- **Edited**: "Close-up, Eye-level, Two knights standing"
- **Result**: Only the framing changes, characters and environment stay identical

#### **Scenario 2: Update Description Only**
- **Original**: "Two knights standing in front of a statue"
- **Edited**: "Two knights standing in front of a statue, one holding a sword"
- **Result**: Only the sword is added, everything else remains the same

#### **Scenario 3: Change Multiple Elements**
- **Original**: "Medium Shot, Eye-level, Two knights standing"
- **Edited**: "Close-up, Low angle, Two knights standing, dramatic lighting"
- **Result**: Only the specified changes (shot type, angle, lighting) are modified

### Benefits

- **Precise Control**: Users can make targeted changes without losing consistency
- **Professional Results**: Maintains visual continuity across the storyboard
- **Efficient Workflow**: No need to regenerate entire storyboards for small changes
- **Quality Assurance**: Ensures only intended elements change

The enhanced consistency editing makes the storyboard generator much more professional and user-friendly, allowing for precise, targeted modifications while maintaining visual continuity.

## 🎯 Enhanced Prompt Comparison System

The consistency editing system has been significantly upgraded to include direct prompt comparison, ensuring maximum visual consistency.

### **Old vs New Prompt Comparison**

The system now provides the AI with both the original and new prompts for direct comparison:

```
ORIGINAL PROMPT: "Two knights standing in front of a statue, Medium Shot, Eye-level"
NEW PROMPT: "Two knights standing in front of a statue, Close-up, Low angle"

CRITICAL INSTRUCTION: Generate an image that is EXACTLY IDENTICAL to the original image, 
except for the specific changes mentioned in the NEW PROMPT.

ANALYSIS OF CHANGES:
• Shot type changed from 'Medium Shot' to 'Close-up'
• Camera angle changed from 'Eye-level' to 'Low angle'

PRESERVATION REQUIREMENTS:
- Keep ALL characters exactly the same (appearance, clothing, positioning, expressions)
- Keep ALL environment/background elements exactly the same (location, objects, lighting, colors)
- Keep ALL composition elements exactly the same (framing, perspective, visual style)
- Keep ALL artistic style exactly the same (rendering, color palette, mood)

ONLY CHANGE: The specific elements mentioned in the changes above. 
Everything else must remain pixel-perfect identical to the original image.
```

### **Key Enhancements**

#### **1. Direct Prompt Comparison**
- **Side-by-Side Analysis**: Shows both old and new prompts clearly
- **Change Detection**: Automatically identifies what changed
- **Visual Clarity**: Makes it crystal clear what should and shouldn't change

#### **2. Detailed Change Analysis**
- **Shot Type Changes**: "Shot type changed from 'Medium Shot' to 'Close-up'"
- **Camera Angle Changes**: "Camera angle changed from 'Eye-level' to 'Low angle'"
- **Description Updates**: "Description updated with new details"

#### **3. Explicit Preservation Requirements**
- **Character Preservation**: Appearance, clothing, positioning, expressions
- **Environment Preservation**: Location, objects, lighting, colors
- **Composition Preservation**: Framing, perspective, visual style
- **Artistic Style Preservation**: Rendering, color palette, mood

#### **4. Ultra-Low Temperature**
- **Temperature 0.1**: Reduced from 0.3 for maximum consistency
- **Deterministic Output**: Minimizes randomness in generation
- **Pixel-Perfect Consistency**: Ensures identical elements remain identical

### **Technical Implementation**

#### **Enhanced Prompt Structure**
```python
comparison_prompt = f"""
ORIGINAL PROMPT: "{old_prompt}"
NEW PROMPT: "{new_prompt}"

CRITICAL INSTRUCTION: Generate an image that is EXACTLY IDENTICAL to the original image, 
except for the specific changes mentioned in the NEW PROMPT.

ANALYSIS OF CHANGES:
{changes_list}

PRESERVATION REQUIREMENTS:
- Keep ALL characters exactly the same
- Keep ALL environment/background elements exactly the same
- Keep ALL composition elements exactly the same
- Keep ALL artistic style exactly the same

ONLY CHANGE: The specific elements mentioned in the changes above.
"""
```

#### **Change Detection Logic**
```python
changes = []
if original_panel.get('shot_type') != panel.get('shot_type'):
    changes.append(f"• Shot type changed from '{original_panel['shot_type']}' to '{panel['shot_type']}'")
if original_panel.get('camera_angle') != panel.get('camera_angle'):
    changes.append(f"• Camera angle changed from '{original_panel['camera_angle']}' to '{panel['camera_angle']}'")
if original_panel.get('description') != panel.get('description'):
    changes.append(f"• Description updated with new details")
```

### **User Experience Benefits**

#### **Maximum Consistency**
- **Pixel-Perfect Preservation**: Unchanged elements remain exactly identical
- **Targeted Changes**: Only specified elements are modified
- **Visual Continuity**: Maintains perfect storyboard consistency

#### **Clear Change Tracking**
- **Transparent Process**: Users can see exactly what changed
- **Predictable Results**: Changes are limited to specified elements
- **Professional Quality**: Results maintain professional storyboard standards

#### **Efficient Workflow**
- **Precise Edits**: Make targeted changes without losing consistency
- **No Regeneration Needed**: Don't need to regenerate entire storyboards
- **Quality Assurance**: Ensures only intended elements change

### **Example Scenarios**

#### **Scenario 1: Shot Type Change**
- **Original**: "Medium Shot, Eye-level, Two knights standing"
- **New**: "Close-up, Eye-level, Two knights standing"
- **Result**: Only the framing changes from medium to close-up, everything else identical

#### **Scenario 2: Camera Angle Change**
- **Original**: "Medium Shot, Eye-level, Two knights standing"
- **New**: "Medium Shot, Low angle, Two knights standing"
- **Result**: Only the camera angle changes, characters and environment identical

#### **Scenario 3: Description Update**
- **Original**: "Two knights standing in front of a statue"
- **New**: "Two knights standing in front of a statue, one holding a sword"
- **Result**: Only the sword is added, everything else remains pixel-perfect identical

### **Quality Assurance**

The enhanced prompt comparison system ensures:
- **Exact Preservation**: Unchanged elements remain identical
- **Targeted Modifications**: Only specified changes are made
- **Professional Results**: Maintains storyboard quality standards
- **Predictable Outcomes**: Users get exactly what they expect

This system makes the storyboard generator incredibly precise and professional, allowing for surgical-level edits while maintaining perfect visual consistency! 🎬✨
