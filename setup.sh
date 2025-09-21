#!/bin/bash

echo "Netlify Asset Downloader Setup"
echo "=============================="

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo "Installing Python dependencies..."
pip install -r requirements.txt

echo ""
echo "Setup complete! Next steps:"
echo ""
echo "1. Run the authentication setup:"
echo "   source venv/bin/activate && python setup_auth.py"
echo ""
echo "2. For immediate download from your input.json (30 assets):"
echo "   source venv/bin/activate && python simple_downloader.py"
echo ""
echo "3. For full download from Netlify API (all 56 pages):"
echo "   - First set up authentication in auth_config.json"
echo "   - Then run: source venv/bin/activate && python netlify_asset_downloader.py"
echo ""
echo "Note: Always activate the virtual environment before running scripts:"
echo "      source venv/bin/activate"
