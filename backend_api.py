#!/usr/bin/env python3
"""
Flask API backend for the Storyboard Generator
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import json
import tempfile
import shutil
import zipfile
from werkzeug.utils import secure_filename
from storyboard_generator import StoryboardGenerator
import uuid
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib.colors import black, darkblue, gray
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import PIL.Image

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Configuration
UPLOAD_FOLDER = 'uploads'
RESULTS_FOLDER = 'storyboard_results'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# Create directories if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULTS_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def create_storyboard_pdf(result, output_path):
    """Create a professional storyboard PDF with images and descriptions."""
    
    # Create PDF document
    doc = SimpleDocTemplate(output_path, pagesize=A4, 
                          rightMargin=72, leftMargin=72, 
                          topMargin=72, bottomMargin=18)
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # Create custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        alignment=TA_CENTER,
        textColor=darkblue
    )
    
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=20,
        alignment=TA_CENTER,
        textColor=gray
    )
    
    panel_title_style = ParagraphStyle(
        'PanelTitle',
        parent=styles['Heading3'],
        fontSize=16,
        spaceAfter=10,
        alignment=TA_LEFT,
        textColor=darkblue
    )
    
    description_style = ParagraphStyle(
        'Description',
        parent=styles['Normal'],
        fontSize=11,
        spaceAfter=15,
        alignment=TA_JUSTIFY,
        leftIndent=20
    )
    
    # Build story
    story = []
    
    # Title page
    story.append(Paragraph("STORYBOARD", title_style))
    story.append(Spacer(1, 20))
    story.append(Paragraph(result['prompt'], subtitle_style))
    story.append(Spacer(1, 30))
    
    # Metadata
    metadata_text = f"""
    <b>Generated:</b> {datetime.fromisoformat(result['timestamp']).strftime('%B %d, %Y at %I:%M %p')}<br/>
    <b>Total Panels:</b> {len(result['panels'])}<br/>
    <b>Images Generated:</b> {len([img for img in result['images'] if img])}<br/>
    """
    if result['reference_images']:
        metadata_text += f"<b>Reference Images:</b> {len(result['reference_images'])}<br/>"
    
    story.append(Paragraph(metadata_text, styles['Normal']))
    story.append(PageBreak())
    
    # Add panels
    for i, (panel, image_path) in enumerate(zip(result['panels'], result['images'])):
        # Panel header
        panel_title = f"Panel {i+1}: {panel['shot_type']} - {panel['camera_angle']}"
        story.append(Paragraph(panel_title, panel_title_style))
        story.append(Spacer(1, 10))
        
        # Add image if available
        if image_path and os.path.exists(image_path):
            try:
                # Resize image to fit page width
                img = PIL.Image.open(image_path)
                img_width, img_height = img.size
                
                # Calculate dimensions to fit page width (max 5 inches)
                max_width = 5 * inch
                max_height = 4 * inch
                
                # Calculate aspect ratio
                aspect_ratio = img_width / img_height
                
                if aspect_ratio > max_width / max_height:
                    # Image is wider, fit to width
                    display_width = max_width
                    display_height = max_width / aspect_ratio
                else:
                    # Image is taller, fit to height
                    display_height = max_height
                    display_width = max_height * aspect_ratio
                
                # Add image to PDF
                story.append(Image(image_path, width=display_width, height=display_height))
                story.append(Spacer(1, 15))
                
            except Exception as e:
                print(f"Error adding image {image_path}: {e}")
                story.append(Paragraph("<i>Image could not be loaded</i>", styles['Italic']))
                story.append(Spacer(1, 15))
        else:
            story.append(Paragraph("<i>No image generated for this panel</i>", styles['Italic']))
            story.append(Spacer(1, 15))
        
        # Add description
        description_text = f"<b>Description:</b> {panel['description']}"
        story.append(Paragraph(description_text, description_style))
        
        # Add spacing between panels
        if i < len(result['panels']) - 1:
            story.append(Spacer(1, 30))
        else:
            story.append(Spacer(1, 20))
    
    # Build PDF
    doc.build(story)

@app.route('/api/generate', methods=['POST'])
def generate_storyboard():
    try:
        # Get form data
        prompt = request.form.get('prompt', '').strip()
        num_panels = int(request.form.get('num_panels', 4))
        
        if not prompt:
            return jsonify({'error': 'Prompt is required'}), 400
        
        if num_panels not in [4, 8, 12]:
            return jsonify({'error': 'Number of panels must be 4, 8, or 12'}), 400
        
        # Handle uploaded files
        reference_images = []
        if 'reference_images' in request.files:
            files = request.files.getlist('reference_images')
            for file in files:
                if file and file.filename and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    # Add timestamp to avoid conflicts
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    filename = f"{timestamp}_{filename}"
                    filepath = os.path.join(UPLOAD_FOLDER, filename)
                    file.save(filepath)
                    reference_images.append(filepath)
        
        # Generate unique session ID
        session_id = str(uuid.uuid4())
        
        # Initialize storyboard generator
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            return jsonify({'error': 'API key not configured'}), 500
        
        generator = StoryboardGenerator(api_key)
        
        # Generate storyboard
        result = generator.create_storyboard(
            user_prompt=prompt,
            num_panels=num_panels,
            reference_images=reference_images
        )
        
        # Save results with session ID
        result['session_id'] = session_id
        result['timestamp'] = datetime.now().isoformat()
        
        # Save to results folder
        result_file = os.path.join(RESULTS_FOLDER, f"{session_id}.json")
        with open(result_file, 'w') as f:
            json.dump(result, f, indent=2)
        
        # Return success response
        return jsonify({
            'success': True,
            'session_id': session_id,
            'message': 'Storyboard generated successfully',
            'panels_count': len(result['panels']),
            'images_count': len([img for img in result['images'] if img is not None])
        })
        
    except Exception as e:
        print(f"Error generating storyboard: {e}")
        return jsonify({'error': f'Failed to generate storyboard: {str(e)}'}), 500

@app.route('/api/results/<session_id>', methods=['GET'])
def get_results(session_id):
    try:
        result_file = os.path.join(RESULTS_FOLDER, f"{session_id}.json")
        
        if not os.path.exists(result_file):
            return jsonify({'error': 'Results not found'}), 404
        
        with open(result_file, 'r') as f:
            result = json.load(f)
        
        return jsonify(result)
        
    except Exception as e:
        print(f"Error getting results: {e}")
        return jsonify({'error': f'Failed to get results: {str(e)}'}), 500

@app.route('/api/regenerate-panel/<session_id>/<int:panel_index>', methods=['POST'])
def regenerate_panel(session_id, panel_index):
    try:
        result_file = os.path.join(RESULTS_FOLDER, f"{session_id}.json")
        
        if not os.path.exists(result_file):
            return jsonify({'error': 'Results not found'}), 404
        
        # Load existing results
        with open(result_file, 'r') as f:
            result = json.load(f)
        
        # Validate panel index
        if panel_index < 0 or panel_index >= len(result['panels']):
            return jsonify({'error': 'Invalid panel index'}), 400
        
        # Get updated panel data from request
        data = request.get_json()
        if not data or 'panel' not in data:
            return jsonify({'error': 'Panel data is required'}), 400
        
        updated_panel = data['panel']
        
        # Validate panel structure
        required_fields = ['shot_type', 'camera_angle', 'description']
        for field in required_fields:
            if field not in updated_panel:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Initialize storyboard generator
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            return jsonify({'error': 'API key not configured'}), 500
        
        generator = StoryboardGenerator(api_key)
        
        # Get original panel for consistency comparison
        original_panel = result['panels'][panel_index]
        
        # Generate new image for the panel with consistency preservation
        print(f"🎨 Regenerating panel {panel_index + 1} for session {session_id}")
        new_image_path = generator._generate_single_image(
            updated_panel, 
            result['reference_images'], 
            panel_index + 1,
            original_panel  # Pass original panel for consistency
        )
        
        # Update the result
        result['panels'][panel_index] = updated_panel
        if new_image_path:
            result['images'][panel_index] = new_image_path
        else:
            result['images'][panel_index] = None
        
        # Update timestamp
        result['last_updated'] = datetime.now().isoformat()
        
        # Save updated results
        with open(result_file, 'w') as f:
            json.dump(result, f, indent=2)
        
        return jsonify({
            'success': True,
            'message': f'Panel {panel_index + 1} regenerated successfully',
            'panel': updated_panel,
            'image_path': new_image_path
        })
        
    except Exception as e:
        print(f"Error regenerating panel: {e}")
        return jsonify({'error': f'Failed to regenerate panel: {str(e)}'}), 500

@app.route('/api/export/<session_id>', methods=['GET'])
def export_storyboard(session_id):
    try:
        result_file = os.path.join(RESULTS_FOLDER, f"{session_id}.json")
        
        if not os.path.exists(result_file):
            return jsonify({'error': 'Results not found'}), 404
        
        with open(result_file, 'r') as f:
            result = json.load(f)
        
        # Create a temporary zip file
        temp_zip = tempfile.NamedTemporaryFile(delete=False, suffix='.zip')
        temp_zip.close()
        
        with zipfile.ZipFile(temp_zip.name, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # Add images to zip
            for i, image_path in enumerate(result['images']):
                if image_path and os.path.exists(image_path):
                    # Get the image filename
                    image_filename = f"panel_{i+1}.png"
                    zipf.write(image_path, image_filename)
            
            # Create and add captions text file
            captions_content = f"Storyboard: {result['prompt']}\n"
            captions_content += f"Generated on: {result['timestamp']}\n"
            if 'last_updated' in result:
                captions_content += f"Last updated: {result['last_updated']}\n"
            captions_content += f"Total panels: {len(result['panels'])}\n\n"
            
            for i, panel in enumerate(result['panels']):
                captions_content += f"Panel {i+1}:\n"
                captions_content += f"  Shot Type: {panel['shot_type']}\n"
                captions_content += f"  Camera Angle: {panel['camera_angle']}\n"
                captions_content += f"  Description: {panel['description']}\n"
                captions_content += f"  Image: {'panel_' + str(i+1) + '.png' if result['images'][i] else 'Not generated'}\n\n"
            
            # Add captions to zip
            zipf.writestr("storyboard_captions.txt", captions_content)
            
            # Add reference images info if any
            if result['reference_images']:
                ref_info = "Reference Images Used:\n"
                for ref_img in result['reference_images']:
                    ref_info += f"- {os.path.basename(ref_img)}\n"
                zipf.writestr("reference_images_info.txt", ref_info)
        
        # Generate a nice filename
        safe_prompt = "".join(c for c in result['prompt'][:50] if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_prompt = safe_prompt.replace(' ', '_')
        zip_filename = f"storyboard_{safe_prompt}_{session_id[:8]}.zip"
        
        return send_file(
            temp_zip.name,
            as_attachment=True,
            download_name=zip_filename,
            mimetype='application/zip'
        )
        
    except Exception as e:
        print(f"Error exporting storyboard: {e}")
        return jsonify({'error': f'Failed to export storyboard: {str(e)}'}), 500

@app.route('/api/export-pdf/<session_id>', methods=['GET'])
def export_storyboard_pdf(session_id):
    try:
        result_file = os.path.join(RESULTS_FOLDER, f"{session_id}.json")
        
        if not os.path.exists(result_file):
            return jsonify({'error': 'Results not found'}), 404
        
        with open(result_file, 'r') as f:
            result = json.load(f)
        
        # Create a temporary PDF file
        temp_pdf = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
        temp_pdf.close()
        
        # Generate PDF
        create_storyboard_pdf(result, temp_pdf.name)
        
        # Generate a nice filename
        safe_prompt = "".join(c for c in result['prompt'][:50] if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_prompt = safe_prompt.replace(' ', '_')
        pdf_filename = f"storyboard_{safe_prompt}_{session_id[:8]}.pdf"
        
        return send_file(
            temp_pdf.name,
            as_attachment=True,
            download_name=pdf_filename,
            mimetype='application/pdf'
        )
        
    except Exception as e:
        print(f"Error exporting PDF: {e}")
        return jsonify({'error': f'Failed to export PDF: {str(e)}'}), 500

@app.route('/api/image/<path:filename>', methods=['GET'])
def get_image(filename):
    try:
        # Security: only allow images from storyboard_images folder
        if not filename.startswith('storyboard_images/'):
            return jsonify({'error': 'Invalid image path'}), 400
        
        if os.path.exists(filename):
            return send_file(filename)
        else:
            return jsonify({'error': 'Image not found'}), 404
            
    except Exception as e:
        print(f"Error serving image: {e}")
        return jsonify({'error': f'Failed to serve image: {str(e)}'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'message': 'Storyboard API is running'})

if __name__ == '__main__':
    print("Starting Storyboard Generator API...")
    print("Make sure to set GEMINI_API_KEY environment variable")
    app.run(debug=True, host='0.0.0.0', port=8000)
