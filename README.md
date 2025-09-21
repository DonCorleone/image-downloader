# Netlify Asset Downloader

A Python tool to download all your assets from Netlify and recreate the folder structure locally.

## Features

- Downloads assets from Netlify Large Media API
- Recreates the exact folder structure locally
- Concurrent downloads for speed
- Progress tracking and error handling
- Skip existing files (resume capability)
- Works with your existing `input.json` data

## Quick Start (Using existing input.json)

If you already have asset data in `input.json`, you can start downloading immediately:

```bash
# Install dependencies
pip install -r requirements.txt

# Download assets from your input.json
python simple_downloader.py
```

## Full Setup (Fetch from Netlify API)

For downloading all assets directly from Netlify:

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set up Authentication

```bash
python setup_auth.py
```

This creates an `auth_config.json` template. You need to fill it with your Netlify authentication details:

1. Open your browser and go to https://app.netlify.com/
2. Log in to your Netlify account
3. Navigate to your site dashboard
4. Open Developer Tools (F12)
5. Go to the Network tab
6. Make this API request:
   ```
   GET https://app.netlify.com/access-control/bb-api/api/v1/large_media_assets/?site_id=8e7e5cd9-0ea9-495e-9f96-411428cdef87&page=1&per_page=15
   ```
7. Right-click on the request in Network tab → "Copy as cURL"
8. Extract the authentication headers and add them to `auth_config.json`

### 3. Run the Full Downloader

```bash
python netlify_asset_downloader.py
```

## Usage Options

### Simple Downloader (from input.json)

```bash
# Basic usage
python simple_downloader.py

# Custom options
python simple_downloader.py \
  --domain https://www.petruschka.ch \
  --input-file input.json \
  --output-dir my_assets \
  --max-concurrent 5
```

### Full Downloader (from Netlify API)

```bash
# Basic usage
python netlify_asset_downloader.py

# Custom options
python netlify_asset_downloader.py \
  --site-id 8e7e5cd9-0ea9-495e-9f96-411428cdef87 \
  --domain https://www.petruschka.ch \
  --output-dir downloaded_assets \
  --max-concurrent 10
```

## Configuration

### Command Line Arguments

- `--domain`: Your website domain (default: https://www.petruschka.ch)
- `--site-id`: Netlify site ID (default: 8e7e5cd9-0ea9-495e-9f96-411428cdef87)
- `--output-dir`: Where to save assets (default: downloaded_assets)
- `--max-concurrent`: Max parallel downloads (default: 10)

### Authentication (auth_config.json)

```json
{
  "headers": {
    "Authorization": "Bearer your_token_here",
    "Cookie": "your_session_cookies_here",
    "X-Requested-With": "XMLHttpRequest",
    "X-CSRF-Token": "your_csrf_token_here"
  }
}
```

## File Structure

After downloading, your assets will be organized like this:

```
downloaded_assets/
├── assets/
│   ├── images/
│   │   ├── ticketino/
│   │   │   ├── 164389/
│   │   │   │   ├── 164389_fly_de_thumb.jpeg
│   │   │   │   └── 164389_ban_de_sma.jpeg
│   │   │   └── 128227/
│   │   │       ├── 128227_fly_de_thumb.jpeg
│   │   │       └── ...
│   │   ├── cd/
│   │   │   ├── 2023w.png
│   │   │   ├── 2023w.jpg
│   │   │   └── ...
│   │   └── impressionen/
│   │       ├── 2023s_030.jpg
│   │       └── ...
└── assets_metadata.json  # Asset metadata (full downloader only)
```

## Progress Tracking

The downloaders show real-time progress:

```
[15/30] ✓ Downloaded: assets/images/cd/2023w.png (4.33 MB) (Rate: 2.5/s, ETA: 6s)
[16/30] ✗ Failed to download assets/missing.jpg: HTTP 404
```

## Error Handling

- **Resume capability**: Skip existing files with correct size
- **Failed downloads**: Listed at the end with error details
- **Network timeouts**: Automatic retry with exponential backoff
- **Rate limiting**: Respectful delays between API requests

## Troubleshooting

### Authentication Issues
- Make sure you're logged into Netlify in your browser
- Check that cookies and tokens in `auth_config.json` are current
- Verify the site ID is correct

### Download Failures
- Check your internet connection
- Some assets might be deleted or moved
- 404 errors are normal for some old assets

### Performance
- Reduce `--max-concurrent` if getting timeouts
- Increase for faster downloads (if your connection can handle it)

## Files

- `netlify_asset_downloader.py` - Full downloader (fetches from API)
- `simple_downloader.py` - Simple downloader (uses input.json)
- `setup_auth.py` - Authentication setup helper
- `requirements.txt` - Python dependencies
- `input.json` - Your existing asset data
- `auth_config.json` - Authentication configuration (created by setup)

## Security Note

**Never commit `auth_config.json` to version control!** It contains your authentication credentials.

The provided `.gitignore` file excludes it automatically.