#!/usr/bin/env python3
"""
Setup Script for Netlify Asset Downloader

This script helps you set up authentication and provides instructions
for downloading all your assets from Netlify.
"""

import json
import os
from pathlib import Path


def create_venv_setup():
    """Create setup instructions"""
    setup_file = Path("setup.sh")
    setup_content = """#!/bin/bash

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
"""
    
    with open(setup_file, 'w') as f:
        f.write(setup_content)
    
    # Make executable
    os.chmod(setup_file, 0o755)
    print(f"Created setup script: {setup_file}")


def show_instructions():
    """Show setup instructions"""
    print("Netlify Asset Downloader - Setup Complete!")
    print("=" * 50)
    print()
    print("Your environment is ready! Here's what you can do:")
    print()
    print("🚀 QUICK START (using your input.json):")
    print("   This downloads the 30 assets you already have in input.json")
    print("   source venv/bin/activate && python simple_downloader.py")
    print()
    print("📡 FULL DOWNLOAD (all 56 pages from Netlify API):")
    print("   This requires authentication setup first:")
    print()
    print("   1. Set up authentication:")
    print("      source venv/bin/activate && python setup_auth.py")
    print()
    print("   2. Get your authentication headers:")
    print("      - Go to https://app.netlify.com/ in your browser")
    print("      - Log in to your account")
    print("      - Open Developer Tools (F12) → Network tab")
    print("      - Navigate to your site's Large Media assets")
    print("      - Find this request in Network tab:")
    print("        GET https://app.netlify.com/access-control/bb-api/api/v1/large_media_assets/?site_id=8e7e5cd9-0ea9-495e-9f96-411428cdef87&page=1&per_page=15")
    print("      - Right-click → Copy as cURL")
    print("      - Extract the Cookie and Authorization headers")
    print("      - Add them to auth_config.json")
    print()
    print("   3. Run the full downloader:")
    print("      source venv/bin/activate && python netlify_asset_downloader.py")
    print()
    print("📁 RESULTS:")
    print("   Your assets will be downloaded to: downloaded_assets/")
    print("   With the exact same folder structure as on Netlify")
    print()
    print("⚡ PERFORMANCE TIPS:")
    print("   - Use --max-concurrent 5 for slower connections")
    print("   - Use --max-concurrent 15 for faster connections")
    print("   - Files are skipped if they already exist with correct size")
    print()
    print("🔍 WHAT'S DOWNLOADED SO FAR:")
    
    # Check what we've downloaded
    downloaded_dir = Path("downloaded_assets")
    if downloaded_dir.exists():
        import subprocess
        try:
            result = subprocess.run(['find', str(downloaded_dir), '-type', 'f'], 
                                 capture_output=True, text=True)
            file_count = len(result.stdout.strip().split('\n')) if result.stdout.strip() else 0
            print(f"   ✓ {file_count} files already downloaded")
            
            # Calculate total size
            total_size = 0
            for file_path in downloaded_dir.rglob('*'):
                if file_path.is_file():
                    total_size += file_path.stat().st_size
            
            total_size_mb = total_size / 1024 / 1024
            print(f"   ✓ Total size: {total_size_mb:.2f} MB")
            
        except Exception as e:
            print(f"   (Could not calculate stats: {e})")
    else:
        print("   No assets downloaded yet")
    
    print()
    print("Need help? Check the README.md file for detailed instructions!")


if __name__ == "__main__":
    create_venv_setup()
    print()
    show_instructions()