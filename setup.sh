#!/bin/bash
# Setup script for Scientific Paper PDF Summarizer

set -e

echo "🔧 Setting up Scientific Paper PDF Summarizer..."

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Create virtual environment if not exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "📥 Upgrading pip..."
pip install --upgrade pip -q

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Create data directories
echo "📁 Creating data directories..."
mkdir -p data/uploads data/chroma_db

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Install Ollama: https://ollama.ai"
echo "2. Pull a model: ollama pull qwen2.5:7b"
echo "3. Run the application:"
echo "   - Backend: uvicorn backend.main:app --reload"
echo "   - Frontend: streamlit run frontend/app.py"
echo "   Or use: ./start.sh"
echo ""
