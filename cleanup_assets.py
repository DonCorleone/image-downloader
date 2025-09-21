#!/usr/bin/env python3
"""
Clean up downloaded assets by removing error pages and keeping only valid files
"""

import os
from pathlib import Path


def clean_assets(assets_dir="downloaded_assets", min_size=2000):
    """
    Remove files that are likely error pages (small HTML files)
    
    Args:
        assets_dir: Directory containing downloaded assets
        min_size: Minimum file size in bytes to keep (error pages are usually ~1KB)
    """
    assets_path = Path(assets_dir)
    
    if not assets_path.exists():
        print(f"Assets directory {assets_dir} not found")
        return
    
    removed_count = 0
    kept_count = 0
    total_size_removed = 0
    total_size_kept = 0
    
    print(f"Cleaning up assets in {assets_dir}...")
    print(f"Removing files smaller than {min_size} bytes (likely error pages)")
    print()
    
    # Walk through all files
    for file_path in assets_path.rglob('*'):
        if file_path.is_file():
            file_size = file_path.stat().st_size
            
            if file_size < min_size:
                # Check if it's an HTML error page
                try:
                    with open(file_path, 'rb') as f:
                        first_bytes = f.read(100)
                        if b'<!doctype html>' in first_bytes.lower() or b'<html' in first_bytes.lower():
                            print(f"Removing error page: {file_path.relative_to(assets_path)} ({file_size} bytes)")
                            file_path.unlink()
                            removed_count += 1
                            total_size_removed += file_size
                            continue
                except:
                    pass
            
            # Keep the file
            kept_count += 1
            total_size_kept += file_size
            if file_size > min_size:
                print(f"✓ Keeping: {file_path.relative_to(assets_path)} ({file_size/1024/1024:.2f} MB)")
    
    # Clean up empty directories
    empty_dirs_removed = 0
    for dir_path in reversed(list(assets_path.rglob('*'))):
        if dir_path.is_dir() and not any(dir_path.iterdir()):
            print(f"Removing empty directory: {dir_path.relative_to(assets_path)}")
            dir_path.rmdir()
            empty_dirs_removed += 1
    
    print()
    print("Cleanup Summary:")
    print(f"✓ Valid files kept: {kept_count}")
    print(f"✗ Error pages removed: {removed_count}")
    print(f"📁 Empty directories removed: {empty_dirs_removed}")
    print(f"💾 Total valid data: {total_size_kept/1024/1024:.2f} MB")
    print(f"🗑️  Junk removed: {total_size_removed/1024:.1f} KB")


if __name__ == "__main__":
    clean_assets()