import requests
import os
import hashlib
from urllib.parse import urlparse
import json

# Simple duplicate tracking
downloaded_hashes = set()

def load_hashes():
    """Load existing hashes to prevent duplicates"""
    global downloaded_hashes
    try:
        if os.path.exists("hashes.json"):
            with open("hashes.json", 'r') as f:
                downloaded_hashes = set(json.load(f))
    except:
        downloaded_hashes = set()

def save_hashes():
    """Save hashes"""
    try:
        with open("hashes.json", 'w') as f:
            json.dump(list(downloaded_hashes), f)
    except:
        pass

def is_safe_image(response):
    """Basic safety checks"""
    content_type = response.headers.get('content-type', '').lower()
    if not content_type.startswith('image/'):
        return False
    if len(response.content) > 10 * 1024 * 1024:  # 10MB limit
        return False
    return True

def get_safe_filename(url):
    """Generate safe filename"""
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)
    if not filename or '.' not in filename:
        filename = "downloaded_image.jpg"
    # Clean filename
    filename = "".join(c for c in filename if c.isalnum() or c in '.-_')
    return filename

def download_image(url):
    """Download single image with checks"""
    try:
        # Basic URL validation
        if not url.startswith(('http://', 'https://')):
            print(f"✗ Invalid URL: {url}")
            return False

        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        # Safety checks
        if not is_safe_image(response):
            print(f"✗ Unsafe file: {url}")
            return False
        
        # Check for duplicates
        content_hash = hashlib.md5(response.content).hexdigest()
        if content_hash in downloaded_hashes:
            print(f"✗ Duplicate detected: {url}")
            return False
        
        # Save image
        filename = get_safe_filename(url)
        filepath = os.path.join("Fetched_Images", filename)
        
        # Handle name conflicts
        counter = 1
        while os.path.exists(filepath):
            name, ext = os.path.splitext(filename)
            filepath = os.path.join("Fetched_Images", f"{name}_{counter}{ext}")
            counter += 1
        
        with open(filepath, 'wb') as f:
            f.write(response.content)
        
        downloaded_hashes.add(content_hash)
        print(f"✓ Successfully fetched: {os.path.basename(filepath)}")
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error: {e}")
        return False
    except Exception as e:
        print(f"✗ An error occurred: {e}")
        return False

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    
    # Load existing data
    load_hashes()
    
    # Create directory
    os.makedirs("Fetched_Images", exist_ok=True)
    
    # Get URLs
    print("Enter image URLs (one per line, press Enter twice when done):")
    urls = []
    while True:
        url = input().strip()
        if not url:
            break
        urls.append(url)
    
    if not urls:
        print("No URLs provided.")
        return
    
    # Download images
    successful = 0
    for i, url in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}] ", end="")
        if download_image(url):
            successful += 1
    
    # Save data
    save_hashes()
    
    print(f"\nCompleted: {successful}/{len(urls)} images downloaded")
    print("\nConnection strengthened. Community enriched.")

if __name__ == "__main__":
    main()