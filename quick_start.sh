#!/bin/bash

# IFRS 9 & Basel III Platform - Quick Start Script
# For macOS/Linux - Run this after copying all code files

echo "🏦 IFRS 9 & Basel III Stress Testing Platform Setup"
echo "=================================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "⬆️  Upgrading pip..."
pip install --upgrade pip --quiet

# Install dependencies
echo ""
echo "📚 Installing dependencies (this may take 2-3 minutes)..."
pip install -r requirements.txt --quiet

# Create __init__.py files if they don't exist
echo ""
echo "📝 Creating package initialization files..."
touch models/__init__.py
touch components/__init__.py
touch utils/__init__.py

# Verify installation
echo ""
echo "🔍 Verifying installation..."
python3 << EOF
try:
    import streamlit
    import pandas
    import numpy
    import sklearn
    import xgboost
    import plotly
    print("✅ All core packages installed successfully!")
except ImportError as e:
    print(f"❌ Installation error: {e}")
    exit(1)
EOF

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 Setup complete!"
    echo ""
    echo "📋 Next steps:"
    echo "1. Ensure all code files are copied into their respective locations"
    echo "2. Run the application with: streamlit run app.py"
    echo "3. Open browser at: http://localhost:8501"
    echo ""
    echo "🚀 To start the application now, run:"
    echo "   streamlit run app.py"
    echo ""
else
    echo ""
    echo "❌ Setup failed. Please check error messages above."
    exit 1
fi