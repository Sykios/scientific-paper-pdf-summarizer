#!/bin/bash
# Startup script for Scientific Paper PDF Summarizer

echo "🚀 Starting Scientific Paper PDF Summarizer..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies if needed
if [ ! -f "venv/requirements_installed" ]; then
    echo "📥 Installing dependencies..."
    pip install --upgrade pip
    pip install -r requirements.txt
    touch venv/requirements_installed
fi

# Create data directories
mkdir -p data/uploads data/chroma_db

# Check if Ollama is running
echo "🔍 Checking Ollama status..."
if ! curl -s http://localhost:11434/api/tags > /dev/null; then
    echo "⚠️  Ollama is not running. Please start Ollama first:"
    echo "   See: https://ollama.ai"
    echo ""
    echo "   After installing, run:"
    echo "   ollama serve"
    echo "   ollama pull qwen2.5:7b"
    echo ""
fi

# Start backend in background
echo "🌐 Starting FastAPI backend..."
uvicorn backend.main:app --reload --port 8000 &
BACKEND_PID=$!

# Wait for backend to start
sleep 3

# Start frontend
echo "🎨 Starting Streamlit frontend..."
streamlit run frontend/app.py

# Cleanup on exit
trap "kill $BACKEND_PID" EXIT
