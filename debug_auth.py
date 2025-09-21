#!/usr/bin/env python3
"""
Debug authentication and test API access
"""

import asyncio
import aiohttp
import json
from pathlib import Path


async def test_api_request():
    """Test the API request with different authentication methods"""
    
    # Load auth config
    auth_config_path = Path("auth_config.json")
    if not auth_config_path.exists():
        print("No auth_config.json found")
        return
    
    with open(auth_config_path, 'r') as f:
        auth_config = json.load(f)
    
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
    
    # Add auth headers
    auth_headers = auth_config.get('headers', {})
    for key, value in auth_headers.items():
        if value and not value.startswith('YOUR_'):
            headers[key] = value
    
    site_id = "8e7e5cd9-0ea9-495e-9f96-411428cdef87"
    url = f"https://app.netlify.com/access-control/bb-api/api/v1/large_media_assets/?site_id={site_id}&page=1&per_page=15"
    
    print("Testing API request...")
    print(f"URL: {url}")
    print("Headers:")
    for key, value in headers.items():
        if key.lower() == 'cookie':
            print(f"  {key}: {value[:50]}...")
        elif key.lower() == 'authorization':
            print(f"  {key}: {value[:20]}...")
        else:
            print(f"  {key}: {value}")
    print()
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(url, headers=headers) as response:
                print(f"Status: {response.status}")
                print(f"Headers: {dict(response.headers)}")
                
                if response.status == 200:
                    data = await response.json()
                    print(f"Success! Found {len(data.get('items', []))} assets")
                    print("First asset:", json.dumps(data.get('items', [{}])[0] if data.get('items') else {}, indent=2))
                else:
                    text = await response.text()
                    print(f"Error response: {text[:200]}...")
                    
        except Exception as e:
            print(f"Request failed: {e}")


if __name__ == "__main__":
    asyncio.run(test_api_request())