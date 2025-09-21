#!/bin/bash

echo "🚀 Starting Storyboard Generator Development Environment"
echo ""

# Check if Python dependencies are installed
echo "📦 Checking Python dependencies..."
pip install -r requirements.txt

# Check if Node.js dependencies are installed
echo "📦 Checking Node.js dependencies..."
npm install

echo ""
echo "🔧 Starting Backend API (Flask) on http://localhost:8000"
echo "🔧 Starting Frontend (Next.js) on http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop both servers"
echo ""

# Start backend in background
python backend_api.py &
BACKEND_PID=$!

# Start frontend in background
npm run dev &
FRONTEND_PID=$!

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Stopping servers..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    exit 0
}

# Set trap to cleanup on script exit
trap cleanup SIGINT SIGTERM

# Wait for both processes
wait
