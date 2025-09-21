#!/usr/bin/env python3
"""
Advanced Asset Discovery

Discovers assets based on multiple patterns:
1. UUID-based filenames (sponsors, impressionen with UUIDs)
2. Year-based patterns (2020, 2021, 2022, 2023, 2024, 2025)
3. Sequential numbering patterns
4. Common file variations
"""

import json
import asyncio
import aiohttp
from pathlib import Path
import re
from itertools import product


async def discover_comprehensive_assets(domain: str, existing_assets: list):
    """
    Comprehensive asset discovery using multiple strategies
    """
    print("🔍 Starting comprehensive asset discovery...")
    
    # Analyze existing patterns
    folders = set()
    years = set()
    seasons = set()
    
    for asset in existing_assets:
        path = asset.get('path', '').strip('/')
        parts = path.split('/')
        
        # Collect folder structures
        for i in range(1, len(parts)):
            folder_path = '/'.join(parts[:i])
            folders.add(folder_path)
        
        # Extract year patterns
        year_match = re.search(r'(20\d{2})', path)
        if year_match:
            years.add(year_match.group(1))
        
        # Extract season patterns (s=summer, f=festival, h=holiday, w=winter)
        season_match = re.search(r'20\d{2}([sfhw])', path)
        if season_match:
            seasons.add(season_match.group(1))
    
    print(f"📁 Found {len(folders)} folder paths")
    print(f"📅 Found years: {sorted(years)}")
    print(f"🌟 Found seasons: {sorted(seasons)}")
    
    return folders, years, seasons


def generate_comprehensive_paths(folders, years, seasons, existing_assets):
    """
    Generate comprehensive potential asset paths
    """
    potential_paths = set()
    existing_paths = {asset.get('path', '').strip('/') for asset in existing_assets}
    
    # 1. Year and season combinations
    all_years = ['2020', '2021', '2022', '2023', '2024', '2025']
    all_seasons = ['s', 'f', 'h', 'w']
    
    print("🎯 Generating year/season combinations...")
    
    # CD assets (common pattern)
    for year in all_years:
        for suffix in ['h.jpg', 'h.png', 'w.jpg', 'w.png', 's.jpg', 's.png', 'f.jpg', 'f.png']:
            path = f"assets/images/cd/{year}{suffix}"
            if path not in existing_paths:
                potential_paths.add(path)
    
    # Impressionen assets with year_season pattern
    for year in all_years:
        for season in all_seasons:
            # Try numbered sequences
            for num in range(1, 51):  # Try 001-050
                for ext in ['jpg', 'png']:
                    path = f"assets/images/impressionen/{year}{season}_{num:03d}.{ext}"
                    if path not in existing_paths:
                        potential_paths.add(path)
    
    # 2. Sponsor variations (common sponsor file patterns)
    print("🏢 Generating sponsor patterns...")
    sponsor_patterns = [
        'logo', 'banner', 'main', 'small', 'large', 'thumb', 'full',
        'primary', 'secondary', 'header', 'footer', 'sidebar'
    ]
    
    for pattern in sponsor_patterns:
        for ext in ['jpg', 'png', 'svg', 'gif']:
            path = f"assets/images/sponsoren/{pattern}.{ext}"
            if path not in existing_paths:
                potential_paths.add(path)
    
    # 3. Additional common patterns
    print("📸 Generating additional patterns...")
    
    # Gallery/portfolio patterns
    for year in all_years:
        for category in ['gallery', 'portfolio', 'events', 'photos']:
            for num in range(1, 21):
                for ext in ['jpg', 'png']:
                    path = f"assets/images/{category}/{year}_{num:03d}.{ext}"
                    if path not in existing_paths:
                        potential_paths.add(path)
    
    # Common asset types
    common_assets = [
        'assets/images/logo.png',
        'assets/images/logo.jpg', 
        'assets/images/logo.svg',
        'assets/images/header.jpg',
        'assets/images/header.png',
        'assets/images/background.jpg',
        'assets/images/background.png',
        'assets/images/hero.jpg',
        'assets/images/hero.png',
        'assets/favicon.ico',
        'assets/favicon.png',
        'assets/images/about.jpg',
        'assets/images/contact.jpg',
        'assets/images/team.jpg',
    ]
    
    for asset in common_assets:
        if asset not in existing_paths:
            potential_paths.add(asset)
    
    return list(potential_paths)


async def test_assets_batch(domain: str, asset_paths: list, max_concurrent: int = 10):
    """
    Test asset existence in batches with better progress reporting
    """
    semaphore = asyncio.Semaphore(max_concurrent)
    existing_assets = []
    tested = 0
    total = len(asset_paths)
    
    async def check_asset(path):
        nonlocal tested
        async with semaphore:
            url = f"{domain}/{path.lstrip('/')}"
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.head(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                        tested += 1
                        if tested % 50 == 0 or tested == total:
                            print(f"   Tested {tested}/{total} paths...")
                        
                        if response.status == 200:
                            size = response.headers.get('content-length', 0)
                            existing_assets.append({
                                'path': f"/{path.lstrip('/')}",
                                'url': url,
                                'size': int(size) if size else 0,
                                'status': response.status,
                                'created_at': '2025-09-20T00:00:00.000Z',  # Placeholder
                                'updated_at': '2025-09-20T00:00:00.000Z',  # Placeholder
                                'state': 'uploaded',
                                'id': f"discovered_{len(existing_assets)}"
                            })
                            print(f"✓ Found: {path}")
                            return True
                        else:
                            return False
            except Exception:
                tested += 1
                return False
    
    print(f"🔍 Testing {total} potential asset paths...")
    tasks = [check_asset(path) for path in asset_paths]
    await asyncio.gather(*tasks, return_exceptions=True)
    
    return existing_assets


async def main():
    """Enhanced discovery process"""
    domain = "https://www.petruschka.ch"
    input_file = "input.json"
    
    # Load existing assets
    try:
        with open(input_file, 'r') as f:
            existing_assets = json.load(f)
        print(f"📋 Loaded {len(existing_assets)} existing assets from {input_file}")
    except Exception as e:
        print(f"❌ Could not load {input_file}: {e}")
        return
    
    # Discover patterns
    folders, years, seasons = await discover_comprehensive_assets(domain, existing_assets)
    
    # Generate potential paths using comprehensive strategy
    potential_paths = generate_comprehensive_paths(folders, years, seasons, existing_assets)
    print(f"📝 Generated {len(potential_paths)} potential asset paths")
    
    # Test in smaller batches for better feedback
    batch_size = 100
    all_found_assets = []
    
    for i in range(0, len(potential_paths), batch_size):
        batch = potential_paths[i:i+batch_size]
        print(f"\n🔍 Testing batch {i//batch_size + 1}/{(len(potential_paths)-1)//batch_size + 1} ({len(batch)} paths)")
        
        found_assets = await test_assets_batch(domain, batch, max_concurrent=8)
        all_found_assets.extend(found_assets)
        
        if found_assets:
            print(f"   ✅ Found {len(found_assets)} assets in this batch!")
        else:
            print(f"   ❌ No assets found in this batch")
    
    if all_found_assets:
        print(f"\n🎉 Discovery complete! Found {len(all_found_assets)} new assets!")
        
        # Save expanded asset list
        all_assets = existing_assets + all_found_assets
        output_file = "comprehensive_assets.json"
        with open(output_file, 'w') as f:
            json.dump(all_assets, f, indent=2)
        
        print(f"💾 Saved comprehensive asset list to: {output_file}")
        print(f"📊 Total assets: {len(all_assets)} (was {len(existing_assets)})")
        
        # Show breakdown
        print(f"\n📈 Discovery Summary:")
        print(f"   • Original assets: {len(existing_assets)}")
        print(f"   • Newly discovered: {len(all_found_assets)}")
        print(f"   • Total assets: {len(all_assets)}")
        
        # Calculate total size
        total_size = sum(asset.get('size', 0) for asset in all_assets)
        print(f"   • Total size: {total_size / 1024 / 1024:.2f} MB")
        
        # Show download command
        print(f"\n🚀 To download all assets:")
        print(f"   python simple_downloader.py --input-file {output_file}")
    else:
        print(f"\n🤔 No new assets found with comprehensive discovery.")
        print(f"   The {len(existing_assets)} assets in input.json might be all that's available.")
        print(f"   You can still download them with:")
        print(f"   python simple_downloader.py")


if __name__ == "__main__":
    asyncio.run(main())