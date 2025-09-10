#!/usr/bin/env python3
"""
Image Fetcher - Downloads images from URLs and organizes them locally
"""

import os
import requests
from urllib.parse import urlparse, unquote
from pathlib import Path
import mimetypes
from datetime import datetime

def create_directory(directory_name):
    """Create directory if it doesn't exist"""
    try:
        os.makedirs(directory_name, exist_ok=True)
        print(f"✓ Directory '{directory_name}' is ready")
        return True
    except PermissionError:
        print("✗ Permission denied: Cannot create directory")
        return False
    except OSError as e:
        print(f"✗ Error creating directory: {e}")
        return False

def extract_filename(url):
    """Extract filename from URL or generate one if not available"""
    # Parse the URL to get the path
    parsed_url = urlparse(url)
    path = unquote(parsed_url.path)  # Handle URL encoded characters
    
    # Try to extract filename from URL path
    if path and '/' in path:
        filename = path.split('/')[-1]
        if filename and '.' in filename:
            return filename
    
    # If no valid filename in URL, generate one with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"image_{timestamp}.jpg"

def is_valid_image_url(url):
    """Check if the URL might point to an image"""
    parsed_url = urlparse(url)
    path = parsed_url.path.lower()
    
    # Common image extensions
    image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff', '.svg'}
    return any(path.endswith(ext) for ext in image_extensions)

def download_image(url, save_directory):
    """Download image from URL and save to directory"""
    try:
        # Validate URL format
        if not url.startswith(('http://', 'https://')):
            print("✗ Invalid URL: Must start with http:// or https://")
            return False
        
        # Warn if URL doesn't look like an image
        if not is_valid_image_url(url):
            print("⚠ Warning: URL doesn't appear to point to an image file")
            response = input("Continue anyway? (y/n): ").lower()
            if response not in ['y', 'yes']:
                print("Download cancelled")
                return False
        
        # Send GET request with headers to mimic browser behavior
        headers = {
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
        }
        
        print(f"⏳ Connecting to {urlparse(url).netloc}...")
        response = requests.get(url, headers=headers, stream=True, timeout=30)
        
        # Check for HTTP errors
        response.raise_for_status()
        
        # Check if content type is image
        content_type = response.headers.get('content-type', '')
        if not content_type.startswith('image/'):
            print(f"⚠ Warning: Server returned content type '{content_type}', expected image")
            response = input("Continue anyway? (y/n): ").lower()
            if response not in ['y', 'yes']:
                print("Download cancelled")
                return False
        
        # Extract or generate filename
        filename = extract_filename(url)
        filepath = os.path.join(save_directory, filename)
        
        # Handle filename conflicts
        counter = 1
        base_name, extension = os.path.splitext(filename)
        while os.path.exists(filepath):
            filename = f"{base_name}_{counter}{extension}"
            filepath = os.path.join(save_directory, filename)
            counter += 1
        
        # Download and save the image
        print(f"📥 Downloading image...")
        with open(filepath, 'wb') as file:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    file.write(chunk)
        
        # Verify the file was created and has content
        if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
            file_size = os.path.getsize(filepath) / 1024  # Convert to KB
            print(f"✅ Success! Image saved as '{filename}' ({file_size:.1f} KB)")
            return True
        else:
            print("✗ Download failed: Empty file created")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"✗ Network error: {e}")
        return False
    except requests.exceptions.HTTPError as e:
        print(f"✗ HTTP error: {e}")
        return False
    except requests.exceptions.Timeout:
        print("✗ Connection timeout: Server took too long to respond")
        return False
    except requests.exceptions.ConnectionError:
        print("✗ Connection error: Could not reach the server")
        return False
    except PermissionError:
        print("✗ Permission denied: Cannot write to file")
        return False
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        return False

def main():
    """Main function"""
    print("=" * 50)
    print("🌐 Image Fetcher - Download images from the web")
    print("=" * 50)
    
    # Create directory for images
    directory_name = "Fetched_Images"
    if not create_directory(directory_name):
        return
    
    # Get URL from user
    try:
        url = input("\n🖼️  Please enter the image URL: ").strip()
        
        if not url:
            print("✗ No URL provided")
            return
        
        # Download the image
        success = download_image(url, directory_name)
        
        if success:
            print(f"\n✨ Image successfully saved in '{directory_name}/' directory")
        else:
            print("\n❌ Failed to download image")
            
    except KeyboardInterrupt:
        print("\n\n👋 Download cancelled by user")
    except EOFError:
        print("\n\n👋 Goodbye!")

if __name__ == "__main__":
    main()