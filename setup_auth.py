#!/usr/bin/env python3
"""
Authentication Helper for Netlify Asset Downloader

This script helps you extract the necessary authentication headers
from your browser session to use with the downloader.
"""

import json
import os
from pathlib import Path


def create_auth_config():
    """Create authentication configuration"""
    print("Netlify Authentication Setup")
    print("=" * 40)
    print()
    print("To download assets from Netlify, you need to provide authentication headers.")
    print("Here's how to get them:")
    print()
    print("1. Open your browser and go to: https://app.netlify.com/")
    print("2. Log in to your Netlify account")
    print("3. Navigate to your site dashboard")
    print("4. Open Developer Tools (F12)")
    print("5. Go to the Network tab")
    print("6. Make the API request you mentioned:")
    print("   GET https://app.netlify.com/access-control/bb-api/api/v1/large_media_assets/?site_id=8e7e5cd9-0ea9-495e-9f96-411428cdef87&page=1&per_page=15")
    print("7. Right-click on the request in the Network tab")
    print("8. Select 'Copy as cURL' or 'Copy request headers'")
    print()
    
    # Create auth config structure
    auth_config = {
        "headers": {
            "Authorization": "Bearer eyJ1dWlkIjoiMGY2M2I1YTQtYWIzZi00MDY4LThjNmEtNzYzMmUxZGU2MjEyIiwiY29va2llRG9tYWluIjoibmV0bGlmeS5jb20iLCJhY3RpdmVTZXNzaW9uSWQiOm51bGwsIm1lc3NlbmdlckV4cGFuZGVkIjpmYWxzZSwicHJvbXB0RGlzbWlzc2VkIjpmYWxzZSwiY29udmVyc2F0aW9uSWQiOiIxNjk3ODM5ODYwMDMyNjkyMzY3Iiwic2NyaXB0SWQiOiIxNjg4NTM4OTg2OTAyNjAxODU4In0=",
            "Cookie": "YOUR_SESSION_COOKIES_HERE",
            "X-Requested-With": "XMLHttpRequest",
            "X-CSRF-Token": "YOUR_CSRF_TOKEN_HERE"
        },
        "instructions": [
            "Replace YOUR_TOKEN_HERE with your actual bearer token (if available)",
            "Replace YOUR_SESSION_COOKIES_HERE with your session cookies",
            "Replace YOUR_CSRF_TOKEN_HERE with your CSRF token (if required)",
            "You can find these in the request headers when making API calls in your browser"
        ]
    }
    
    config_file = Path("auth_config.json")
    with open(config_file, 'w') as f:
        json.dump(auth_config, f, indent=2)
    
    print(f"Created template configuration file: {config_file}")
    print()
    print("Please edit this file with your actual authentication details.")
    print("The downloader will automatically use this file if it exists.")
    print()
    print("IMPORTANT: Do not commit this file to version control!")
    print("Add it to your .gitignore file.")


def create_gitignore():
    """Create .gitignore file"""
    gitignore_content = """# Authentication files
auth_config.json

# Downloaded assets
downloaded_assets/
assets/

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
env.bak/
venv.bak/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
"""
    
    gitignore_file = Path(".gitignore")
    if not gitignore_file.exists():
        with open(gitignore_file, 'w') as f:
            f.write(gitignore_content)
        print(f"Created .gitignore file: {gitignore_file}")
    else:
        print(".gitignore already exists")


if __name__ == "__main__":
    create_auth_config()
    create_gitignore()
    print("\nNext steps:")
    print("1. pip install -r requirements.txt")
    print("2. Edit auth_config.json with your authentication details")
    print("3. Run: python netlify_asset_downloader.py")