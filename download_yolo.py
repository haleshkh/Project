# Download YOLOv3-320 files from:
# https://pjreddie.com/media/files/yolov3.weights
# https://raw.githubusercontent.com/AlexeyAB/darknet/master/cfg/yolov3.cfg

"""
Download YOLOv3 model files for vehicle detection.
"""
import os
import sys
import urllib.request
import hashlib
from urllib.error import URLError

YOLO_FILES = {
    'yolov3.weights': {
        'url': 'https://pjreddie.com/media/files/yolov3.weights',
        'size': 248007048,
        'md5': '523e4e69e1d015393a1b0a441cef1d9c'
    },
    'yolov3.cfg': {
        'url': 'https://raw.githubusercontent.com/AlexeyAB/darknet/master/cfg/yolov3.cfg',
        'size': 8342,
    }
}

def download_file(url, filepath, expected_size=None, expected_md5=None):
    """Download a file and verify its size and MD5 if provided."""
    print(f"Downloading {os.path.basename(filepath)}...")
    
    try:
        # Create SSL context that doesn't verify certificates
        ssl_context = ssl._create_unverified_context()
        
        # Download with progress
        def report_progress(count, block_size, total_size):
            percent = int(count * block_size * 100 / total_size)
            print(f"\rProgress: {percent}%", end='', flush=True)
        
        urllib.request.urlretrieve(
            url,
            filepath,
            reporthook=report_progress,
            context=ssl_context
        )
        print("\nDownload complete.")
        
        # Verify file size
        if expected_size:
            actual_size = os.path.getsize(filepath)
            if actual_size != expected_size:
                print(f"Error: File size mismatch. Expected {expected_size}, got {actual_size}")
                return False
        
        # Verify MD5 if provided
        if expected_md5:
            with open(filepath, 'rb') as f:
                md5 = hashlib.md5(f.read()).hexdigest()
                if md5 != expected_md5:
                    print(f"Error: MD5 mismatch. Expected {expected_md5}, got {md5}")
                    return False
        
        return True
    except Exception as e:
        print(f"\nError downloading {url}: {e}")
        return False

def main():
    # Create models directory
    models_dir = os.path.join(os.path.dirname(__file__), 'models')
    os.makedirs(models_dir, exist_ok=True)
    
    # Download and verify each file
    success = True
    for filename, info in YOLO_FILES.items():
        filepath = os.path.join(models_dir, filename)
        
        # Skip if file exists and size matches (for weights file)
        if os.path.exists(filepath):
            if 'size' in info and os.path.getsize(filepath) == info['size']:
                print(f"{filename} already exists with correct size.")
                continue
        
        if not download_file(
            info['url'],
            filepath,
            info.get('size'),
            info.get('md5')
        ):
            success = False
            break
    
    if success:
        print("\nAll files downloaded and verified successfully!")
    else:
        print("\nSome downloads failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()