#!/usr/bin/env python3
from flask import Flask
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route('/api/health', methods=['GET'])
def health_check():
    return {'status': 'healthy', 'message': 'Test API is running'}

if __name__ == '__main__':
    print("Starting test backend...")
    app.run(debug=True, host='0.0.0.0', port=5001)
