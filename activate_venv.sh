#!/bin/bash
# Activation script for the virtual environment

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "✓ Virtual environment activated!"
echo "✓ Dependencies installed!"
echo ""
echo "You can now run:"
echo "  python generate_dataset.py"
echo ""
echo "To deactivate later, run: deactivate"
