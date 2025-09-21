#!/usr/bin/env python3
"""
Netlify Asset Downloader

This script downloads all assets from Netlify Large Media API and 
recreates the folder structure locally.
"""

import json
import os
import sys
import time
import asyncio
import aiohttp
import aiofiles
from pathlib import Path
from urllib.parse import urljoin, urlparse
from typing import List, Dict, Optional
import argparse


class NetlifyAssetDownloader:
    def __init__(self, site_id: str, domain: str, output_dir: str = "assets", max_concurrent: int = 10):
        """
        Initialize the Netlify Asset Downloader
        
        Args:
            site_id: Netlify site ID
            domain: Domain where assets are hosted (e.g., https://www.petruschka.ch)
            output_dir: Local directory to save assets
            max_concurrent: Maximum concurrent downloads
        """
        self.site_id = site_id
        self.domain = domain.rstrip('/')
        self.output_dir = Path(output_dir)
        self.max_concurrent = max_concurrent
        self.api_base = "https://app.netlify.com/access-control/bb-api/api/v1/large_media_assets/"
        
        # Create output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Session configuration
        self.session = None
        self.semaphore = asyncio.Semaphore(max_concurrent)
        
        # Progress tracking
        self.total_assets = 0
        self.downloaded_count = 0
        self.failed_downloads = []
        
    async def get_session_headers(self) -> Dict[str, str]:
        """
        Get headers for Netlify API requests.
        Loads authentication from auth_config.json if available.
        """
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Referer': 'https://app.netlify.com/',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin',
        }
        
        # Load authentication from config file
        auth_config_path = Path("auth_config.json")
        if auth_config_path.exists():
            try:
                with open(auth_config_path, 'r') as f:
                    auth_config = json.load(f)
                    auth_headers = auth_config.get('headers', {})
                    
                    # Add authentication headers
                    for key, value in auth_headers.items():
                        if value and not value.startswith('YOUR_'):
                            headers[key] = value
                    
                    print("Loaded authentication configuration")
            except Exception as e:
                print(f"Warning: Could not load auth configuration: {e}")
        else:
            print("Warning: No auth_config.json found. You may need to set up authentication.")
            print("Run 'python setup_auth.py' to create the authentication configuration.")
        
        return headers
    
    async def fetch_assets_page(self, page: int, per_page: int = 15) -> Optional[Dict]:
        """Fetch a single page of assets from Netlify API"""
        url = f"{self.api_base}?site_id={self.site_id}&page={page}&per_page={per_page}"
        headers = await self.get_session_headers()
        
        try:
            async with self.session.get(url, headers=headers) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    print(f"Failed to fetch page {page}: HTTP {response.status}")
                    return None
        except Exception as e:
            print(f"Error fetching page {page}: {e}")
            return None
    
    async def fetch_all_assets(self, per_page: int = 15) -> List[Dict]:
        """Fetch all assets from all pages"""
        all_assets = []
        page = 1
        
        print("Fetching asset metadata from Netlify API...")
        
        while True:
            print(f"Fetching page {page}...")
            page_data = await self.fetch_assets_page(page, per_page)
            
            if not page_data:
                break
            
            # The API returns a list directly, not a dict with 'items'
            if isinstance(page_data, list):
                assets = page_data
            else:
                assets = page_data.get('items', [])
            
            if not assets:
                break
                
            all_assets.extend(assets)
            
            print(f"Found {len(assets)} assets on page {page}")
            
            # Check if we have more pages
            if len(assets) < per_page:
                break
                
            page += 1
            
            # Add small delay to be respectful to the API
            await asyncio.sleep(0.1)
        
        print(f"Total assets found: {len(all_assets)}")
        return all_assets
    
    async def download_asset(self, asset: Dict) -> bool:
        """Download a single asset"""
        async with self.semaphore:
            path = asset.get('path', '')
            if not path:
                print(f"Asset {asset.get('id', 'unknown')} has no path")
                return False
            
            # Remove leading slash if present
            path = path.lstrip('/')
            
            # Create full URL
            asset_url = f"{self.domain}/{path}"
            
            # Create local file path
            local_path = self.output_dir / path
            local_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Skip if file already exists and has correct size
            if local_path.exists():
                expected_size = asset.get('size', 0)
                if expected_size > 0 and local_path.stat().st_size == expected_size:
                    self.downloaded_count += 1
                    print(f"✓ Skipping existing file: {path}")
                    return True
            
            try:
                async with self.session.get(asset_url) as response:
                    if response.status == 200:
                        async with aiofiles.open(local_path, 'wb') as f:
                            async for chunk in response.content.iter_chunked(8192):
                                await f.write(chunk)
                        
                        self.downloaded_count += 1
                        print(f"✓ Downloaded: {path} ({asset.get('size', 0)} bytes)")
                        return True
                    else:
                        error_msg = f"Failed to download {path}: HTTP {response.status}"
                        print(f"✗ {error_msg}")
                        self.failed_downloads.append({'asset': asset, 'error': error_msg})
                        return False
                        
            except Exception as e:
                error_msg = f"Error downloading {path}: {e}"
                print(f"✗ {error_msg}")
                self.failed_downloads.append({'asset': asset, 'error': error_msg})
                return False
    
    async def download_all_assets(self, assets: List[Dict]):
        """Download all assets concurrently"""
        self.total_assets = len(assets)
        self.downloaded_count = 0
        self.failed_downloads = []
        
        print(f"\nStarting download of {self.total_assets} assets...")
        print(f"Output directory: {self.output_dir.absolute()}")
        print(f"Max concurrent downloads: {self.max_concurrent}")
        print("-" * 50)
        
        # Create download tasks
        tasks = [self.download_asset(asset) for asset in assets]
        
        # Execute downloads
        await asyncio.gather(*tasks, return_exceptions=True)
        
        # Print summary
        print("-" * 50)
        print(f"Download completed!")
        print(f"Successfully downloaded: {self.downloaded_count}/{self.total_assets}")
        if self.failed_downloads:
            print(f"Failed downloads: {len(self.failed_downloads)}")
            print("\nFailed downloads:")
            for failure in self.failed_downloads[:10]:  # Show first 10 failures
                print(f"  - {failure['asset'].get('path', 'unknown')}: {failure['error']}")
            if len(self.failed_downloads) > 10:
                print(f"  ... and {len(self.failed_downloads) - 10} more")
    
    async def run(self):
        """Main execution method"""
        # Create aiohttp session
        connector = aiohttp.TCPConnector(limit=self.max_concurrent * 2)
        timeout = aiohttp.ClientTimeout(total=30)
        
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            self.session = session
            
            # Fetch all assets metadata
            assets = await self.fetch_all_assets()
            
            if not assets:
                print("No assets found or failed to fetch assets.")
                return
            
            # Save assets metadata to JSON file
            metadata_file = self.output_dir / "assets_metadata.json"
            with open(metadata_file, 'w') as f:
                json.dump(assets, f, indent=2)
            print(f"Saved assets metadata to: {metadata_file}")
            
            # Download all assets
            await self.download_all_assets(assets)


def main():
    parser = argparse.ArgumentParser(description='Download Netlify Large Media assets')
    parser.add_argument('--site-id', 
                       default='8e7e5cd9-0ea9-495e-9f96-411428cdef87',
                       help='Netlify site ID')
    parser.add_argument('--domain', 
                       default='https://www.petruschka.ch',
                       help='Domain where assets are hosted')
    parser.add_argument('--output-dir', 
                       default='downloaded_assets',
                       help='Output directory for downloaded assets')
    parser.add_argument('--max-concurrent', 
                       type=int, 
                       default=10,
                       help='Maximum concurrent downloads')
    
    args = parser.parse_args()
    
    print("Netlify Asset Downloader")
    print("=" * 50)
    print(f"Site ID: {args.site_id}")
    print(f"Domain: {args.domain}")
    print(f"Output directory: {args.output_dir}")
    print(f"Max concurrent downloads: {args.max_concurrent}")
    print()
    
    downloader = NetlifyAssetDownloader(
        site_id=args.site_id,
        domain=args.domain,
        output_dir=args.output_dir,
        max_concurrent=args.max_concurrent
    )
    
    try:
        asyncio.run(downloader.run())
    except KeyboardInterrupt:
        print("\nDownload interrupted by user.")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()