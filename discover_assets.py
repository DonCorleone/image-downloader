#!/usr/bin/env python3
"""
Alternative Asset Discovery

Since API authentication is complex, this script helps you:
1. Use your existing input.json data
2. Discover more assets by examining file patterns
3. Build a comprehensive list for downloading
"""

import json
import asyncio
import aiohttp
from pathlib import Path
from urllib.parse import urljoin
import re


async def discover_assets_from_patterns(domain: str, existing_assets: list):
    """
    Try to discover more assets based on patterns in existing data
    """
    print("Analyzing existing asset patterns...")
    
    # Extract patterns from existing assets
    folders = set()
    file_patterns = set()
    
    for asset in existing_assets:
        path = asset.get('path', '').strip('/')
        parts = path.split('/')
        
        # Collect folder structures
        for i in range(1, len(parts)):
            folder_path = '/'.join(parts[:i])
            folders.add(folder_path)
        
        # Collect filename patterns
        if parts:
            filename = parts[-1]
            # Extract patterns like: 123456_type_lang_size.ext
            match = re.match(r'(\d+)_([^_]+)_([^_]+)_([^.]+)\.(.*)', filename)
            if match:
                file_patterns.add(match.groups())
    
    print(f"Found {len(folders)} unique folder paths")
    print(f"Found {len(file_patterns)} file patterns")
    
    # Show some examples
    print("\nFolder examples:")
    for folder in sorted(list(folders))[:10]:
        print(f"  /{folder}")
    
    print("\nFile pattern examples:")
    for pattern in list(file_patterns)[:5]:
        print(f"  {pattern}")
    
    return folders, file_patterns


async def test_asset_existence(domain: str, asset_paths: list, max_concurrent: int = 10):
    """
    Test if assets exist by making HEAD requests
    """
    semaphore = asyncio.Semaphore(max_concurrent)
    existing_assets = []
    
    async def check_asset(path):
        async with semaphore:
            url = f"{domain}/{path.lstrip('/')}"
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.head(url) as response:
                        if response.status == 200:
                            size = response.headers.get('content-length', 0)
                            existing_assets.append({
                                'path': f"/{path.lstrip('/')}",
                                'url': url,
                                'size': int(size) if size else 0,
                                'status': response.status
                            })
                            print(f"✓ Found: {path}")
                            return True
                        else:
                            return False
            except Exception:
                return False
    
    print(f"\nTesting {len(asset_paths)} potential asset paths...")
    tasks = [check_asset(path) for path in asset_paths]
    await asyncio.gather(*tasks, return_exceptions=True)
    
    return existing_assets


def generate_potential_paths(folders, file_patterns, existing_assets):
    """
    Generate potential asset paths based on patterns
    """
    potential_paths = set()
    
    # Get existing paths to avoid duplicates
    existing_paths = {asset.get('path', '').strip('/') for asset in existing_assets}
    
    # Generate variations based on patterns
    for folder in folders:
        if 'ticketino' in folder:
            # Generate common ticketino variations
            numbers = re.findall(r'\d+', folder)
            if numbers:
                base_num = numbers[-1]
                # Try variations around the number
                for offset in range(-10, 11):
                    try:
                        new_num = str(int(base_num) + offset)
                        new_folder = folder.replace(base_num, new_num)
                        
                        # Add common file variations
                        for suffix in ['_fly_de_thumb.jpeg', '_ban_de_sma.jpeg', '_fly_de_tab.jpeg']:
                            path = f"{new_folder}/{new_num}{suffix}"
                            if path not in existing_paths:
                                potential_paths.add(path)
                    except ValueError:
                        continue
    
    # Add common asset types
    common_patterns = [
        'assets/images/cd/2024w.png',
        'assets/images/cd/2024w.jpg',
        'assets/images/cd/2020h.png',
        'assets/images/cd/2020h.jpg',
        'assets/images/impressionen/2024s_001.jpg',
        'assets/images/impressionen/2024s_002.jpg',
    ]
    
    for pattern in common_patterns:
        if pattern not in existing_paths:
            potential_paths.add(pattern)
    
    return list(potential_paths)


async def main():
    """Main discovery process"""
    domain = "https://www.petruschka.ch"
    input_file = "input.json"
    
    # Load existing assets
    try:
        with open(input_file, 'r') as f:
            existing_assets = json.load(f)
        print(f"Loaded {len(existing_assets)} existing assets from {input_file}")
    except Exception as e:
        print(f"Could not load {input_file}: {e}")
        return
    
    # Discover patterns
    folders, file_patterns = await discover_assets_from_patterns(domain, existing_assets)
    
    # Generate potential new paths
    potential_paths = generate_potential_paths(folders, file_patterns, existing_assets)
    print(f"\nGenerated {len(potential_paths)} potential asset paths to test")
    
    # Test a sample of potential paths
    sample_paths = potential_paths[:50]  # Test first 50
    print(f"Testing first {len(sample_paths)} paths...")
    
    found_assets = await test_asset_existence(domain, sample_paths, max_concurrent=5)
    
    if found_assets:
        print(f"\n🎉 Found {len(found_assets)} new assets!")
        
        # Save expanded asset list
        all_assets = existing_assets + found_assets
        output_file = "expanded_assets.json"
        with open(output_file, 'w') as f:
            json.dump(all_assets, f, indent=2)
        
        print(f"Saved expanded asset list to: {output_file}")
        print(f"Total assets: {len(all_assets)}")
        
        # Show download command
        print(f"\nTo download all assets:")
        print(f"python simple_downloader.py --input-file {output_file}")
    else:
        print("\nNo new assets found with this pattern matching approach.")
        print("The 30 assets in input.json might be all that's currently available.")


if __name__ == "__main__":
    asyncio.run(main())