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
