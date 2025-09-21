#!/usr/bin/env python3
"""
Simple Asset Downloader for existing input.json

This script downloads assets from the existing input.json file
without needing to fetch from the Netlify API first.
"""

import json
import os
import asyncio
import aiohttp
import aiofiles
from pathlib import Path
from typing import List, Dict
import time


class SimpleAssetDownloader:
    def __init__(self, domain: str, input_file: str = "input.json", output_dir: str = "downloaded_assets", max_concurrent: int = 10):
        """
        Initialize the Simple Asset Downloader
        
        Args:
            domain: Domain where assets are hosted (e.g., https://www.petruschka.ch)
            input_file: JSON file containing asset data
            output_dir: Local directory to save assets
            max_concurrent: Maximum concurrent downloads
        """
        self.domain = domain.rstrip('/')
        self.input_file = input_file
        self.output_dir = Path(output_dir)
        self.max_concurrent = max_concurrent
        
        # Create output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Session configuration
        self.session = None
        self.semaphore = asyncio.Semaphore(max_concurrent)
        
        # Progress tracking
        self.total_assets = 0
        self.downloaded_count = 0
        self.failed_downloads = []
        self.start_time = None
    
    def load_assets(self) -> List[Dict]:
        """Load assets from input.json"""
        try:
            with open(self.input_file, 'r') as f:
                assets = json.load(f)
            print(f"Loaded {len(assets)} assets from {self.input_file}")
            return assets
        except Exception as e:
            print(f"Error loading {self.input_file}: {e}")
            return []
    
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
                    self.print_progress(f"✓ Skipping existing file: {path}")
                    return True
            
            try:
                async with self.session.get(asset_url) as response:
                    if response.status == 200:
                        async with aiofiles.open(local_path, 'wb') as f:
                            async for chunk in response.content.iter_chunked(8192):
                                await f.write(chunk)
                        
                        self.downloaded_count += 1
                        size_mb = asset.get('size', 0) / 1024 / 1024
                        self.print_progress(f"✓ Downloaded: {path} ({size_mb:.2f} MB)")
                        return True
                    else:
                        error_msg = f"Failed to download {path}: HTTP {response.status}"
                        self.print_progress(f"✗ {error_msg}")
                        self.failed_downloads.append({'asset': asset, 'error': error_msg})
                        return False
                        
            except Exception as e:
                error_msg = f"Error downloading {path}: {e}"
                self.print_progress(f"✗ {error_msg}")
                self.failed_downloads.append({'asset': asset, 'error': error_msg})
                return False
    
    def print_progress(self, message: str):
        """Print progress with stats"""
        if self.start_time:
            elapsed = time.time() - self.start_time
            rate = self.downloaded_count / elapsed if elapsed > 0 else 0
            eta = (self.total_assets - self.downloaded_count) / rate if rate > 0 else 0
            print(f"[{self.downloaded_count}/{self.total_assets}] {message} (Rate: {rate:.1f}/s, ETA: {eta:.0f}s)")
        else:
            print(f"[{self.downloaded_count}/{self.total_assets}] {message}")
    
    async def download_all_assets(self, assets: List[Dict]):
        """Download all assets concurrently"""
        self.total_assets = len(assets)
        self.downloaded_count = 0
        self.failed_downloads = []
        self.start_time = time.time()
        
        print(f"\nStarting download of {self.total_assets} assets...")
        print(f"Output directory: {self.output_dir.absolute()}")
        print(f"Max concurrent downloads: {self.max_concurrent}")
        print(f"Domain: {self.domain}")
        print("-" * 80)
        
        # Create download tasks
        tasks = [self.download_asset(asset) for asset in assets]
        
        # Execute downloads
        await asyncio.gather(*tasks, return_exceptions=True)
        
        # Print summary
        elapsed = time.time() - self.start_time
        print("-" * 80)
        print(f"Download completed in {elapsed:.1f} seconds!")
        print(f"Successfully downloaded: {self.downloaded_count}/{self.total_assets}")
        
        if self.failed_downloads:
            print(f"Failed downloads: {len(self.failed_downloads)}")
            print("\nFailed downloads:")
            for failure in self.failed_downloads[:10]:  # Show first 10 failures
                print(f"  - {failure['asset'].get('path', 'unknown')}: {failure['error']}")
            if len(self.failed_downloads) > 10:
                print(f"  ... and {len(self.failed_downloads) - 10} more")
        
        # Calculate total size downloaded
        total_size = sum(asset.get('size', 0) for asset in assets if asset.get('id') not in [f['asset']['id'] for f in self.failed_downloads])
        total_size_mb = total_size / 1024 / 1024
        print(f"Total size downloaded: {total_size_mb:.2f} MB")
    
    async def run(self):
        """Main execution method"""
        # Load assets
        assets = self.load_assets()
        if not assets:
            print("No assets to download.")
            return
        
        # Create aiohttp session
        connector = aiohttp.TCPConnector(limit=self.max_concurrent * 2)
        timeout = aiohttp.ClientTimeout(total=60)
        
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            self.session = session
            await self.download_all_assets(assets)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Download assets from input.json')
    parser.add_argument('--domain', 
                       default='https://www.petruschka.ch',
                       help='Domain where assets are hosted')
    parser.add_argument('--input-file', 
                       default='input.json',
                       help='Input JSON file with asset data')
    parser.add_argument('--output-dir', 
                       default='downloaded_assets',
                       help='Output directory for downloaded assets')
    parser.add_argument('--max-concurrent', 
                       type=int, 
                       default=10,
                       help='Maximum concurrent downloads')
    
    args = parser.parse_args()
    
    print("Simple Asset Downloader")
    print("=" * 50)
    print(f"Domain: {args.domain}")
    print(f"Input file: {args.input_file}")
    print(f"Output directory: {args.output_dir}")
    print(f"Max concurrent downloads: {args.max_concurrent}")
    print()
    
    downloader = SimpleAssetDownloader(
        domain=args.domain,
        input_file=args.input_file,
        output_dir=args.output_dir,
        max_concurrent=args.max_concurrent
    )
    
    try:
        asyncio.run(downloader.run())
    except KeyboardInterrupt:
        print("\nDownload interrupted by user.")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()