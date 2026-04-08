"""
Verify and repair YOLO model files.
"""
import os
import sys
import hashlib

EXPECTED_FILES = {
    'yolov3.weights': {
        'size': 248007048,
        'md5': 'c84e5b99d0e52cd466ae710cadf6d84c',
        'url': 'https://pjreddie.com/media/files/yolov3.weights'
    },
    'yolov3.cfg': {
        'size': 8342,
        'url': 'https://raw.githubusercontent.com/pjreddie/darknet/master/cfg/yolov3.cfg'
    },
    'coco.names': {
        'size': 624,
        'content': 'person\nbicycle\ncar\nmotorbike\naeroplane\nbus\ntrain\ntruck\nboat\ntraffic light\nfire hydrant\nstop sign\nparking meter\nbench\nbird\ncat\ndog\nhorse\nsheep\ncow\nelephant\nbear\nzebra\ngiraffe\nbackpack\numbrella\nhandbag\ntie\nsuitcase\nfrisbee\nskis\nsnowboard\nsports ball\nkite\nbaseball bat\nbaseball glove\nskateboard\nsurfboard\ntennis racket\nbottle\nwine glass\ncup\nfork\nknife\nspoon\nbowl\nbanana\napple\nsandwich\norange\nbroccoli\ncarrot\nhot dog\npizza\ndonut\ncake\nchair\nsofa\npottedplant\nbed\ndiningtable\ntoilet\ntvmonitor\nlaptop\nmouse\nremote\nkeyboard\ncell phone\nmicrowave\noven\ntoaster\nsink\nrefrigerator\nbook\nclock\nvase\nscissors\nteddy bear\nhair drier\ntoothbrush'
    }
}

def verify_file(filepath, info):
    """Verify a file's size and optionally its MD5 hash."""
    if not os.path.exists(filepath):
        print(f"ERROR: {filepath} is missing")
        return False
    
    actual_size = os.path.getsize(filepath)
    if actual_size != info['size']:
        print(f"ERROR: {filepath} has wrong size")
        print(f"Expected: {info['size']} bytes")
        print(f"Actual: {actual_size} bytes")
        return False
    
    if 'md5' in info:
        with open(filepath, 'rb') as f:
            md5 = hashlib.md5(f.read()).hexdigest()
            if md5 != info['md5']:
                print(f"ERROR: {filepath} has wrong MD5 hash")
                print(f"Expected: {info['md5']}")
                print(f"Actual: {md5}")
                return False
    
    return True

def main():
    models_dir = os.path.join(os.path.dirname(__file__), 'models')
    if not os.path.exists(models_dir):
        os.makedirs(models_dir)
    
    all_valid = True
    for filename, info in EXPECTED_FILES.items():
        filepath = os.path.join(models_dir, filename)
        print(f"\nVerifying {filename}...")
        
        if filename == 'coco.names' and (not os.path.exists(filepath) or os.path.getsize(filepath) != info['size']):
            print(f"Recreating {filename}...")
            # Write with Unix newlines to ensure consistent size across platforms
            with open(filepath, 'w', newline='\n') as f:
                f.write(info['content'])
            print(f"{filename} has been created")
        
        if not verify_file(filepath, info):
            all_valid = False
            print("\nTo fix this file:")
            if 'url' in info:
                print(f"1. Download from: {info['url']}")
                print(f"2. Save as: {filepath}")
                if 'md5' in info:
                    print(f"3. Verify MD5: {info['md5']}")
            elif filename == 'coco.names':
                print("Run this script again to recreate the file")
            else:
                print("Unknown error - please check file manually")
    
    if all_valid:
        print("\nAll model files are valid!")
    else:
        print("\nSome files need to be fixed. See instructions above.")
        print("\nAfter fixing the files, run this script again to verify.")
        sys.exit(1)

if __name__ == "__main__":
    main()