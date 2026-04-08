"""
Small script to download YOLOv3 model files (weights, cfg, names).

Places files into the `models/` directory next to this script.
"""
import os
import sys
import urllib.request
import ssl


def download_file(url, filepath):
    """Download a file from a URL with a simple progress indicator."""
    try:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        print(f"Downloading {url} -> {filepath}")
        with urllib.request.urlopen(url, context=ctx) as resp, open(filepath, 'wb') as out:
            total = resp.getheader('Content-Length')
            if total:
                total = int(total)
            downloaded = 0
            chunk = resp.read(8192)
            while chunk:
                out.write(chunk)
                downloaded += len(chunk)
                if total:
                    pct = downloaded * 100 / total
                    sys.stdout.write(f"\r{downloaded/1024/1024:.2f}MB of {total/1024/1024:.2f}MB ({pct:.1f}%)")
                else:
                    sys.stdout.write(f"\r{downloaded/1024/1024:.2f}MB downloaded")
                sys.stdout.flush()
                chunk = resp.read(8192)
        print("\nDownload finished")
        return True
    except Exception as e:
        print(f"Error downloading {url}: {e}")
        return False


def main():
    base = os.path.dirname(__file__)
    models_dir = os.path.join(base, 'models')
    os.makedirs(models_dir, exist_ok=True)

    # URL and expected sizes (in bytes) when known. If size doesn't match, we'll redownload.
    files = {
        # (url, expected_size, expected_md5)
        'yolov3.weights': ('https://pjreddie.com/media/files/yolov3.weights', 248007048, '523e4e69e1d015393a1b0a441cef1d9c'),
        'yolov3.cfg': ('https://raw.githubusercontent.com/pjreddie/darknet/master/cfg/yolov3.cfg', 8342, None),
        'coco.names': ('https://raw.githubusercontent.com/pjreddie/darknet/master/data/coco.names', 624, None)
    }

    ok = True
    for name, info in files.items():
        url, expected_size, expected_md5 = info
        dest = os.path.join(models_dir, name)
        need_download = False
        if not os.path.exists(dest):
            need_download = True
            reason = 'missing'
        else:
            try:
                actual = os.path.getsize(dest)
            except OSError:
                actual = -1
            if expected_size and actual != expected_size:
                need_download = True
                reason = f'size mismatch (actual={actual}, expected={expected_size})'
            else:
                # If md5 is provided, verify the checksum
                if expected_md5:
                    try:
                        import hashlib
                        with open(dest, 'rb') as f:
                            md5 = hashlib.md5(f.read()).hexdigest()
                        if md5 != expected_md5:
                            need_download = True
                            reason = f'md5 mismatch (actual={md5}, expected={expected_md5})'
                    except Exception:
                        need_download = True
                        reason = 'md5 check failed'

        if need_download:
            print(f"Will download {name} because: {reason}")
            if not download_file(url, dest):
                ok = False
        else:
            print(f"{name} exists and matches expected size, skipping")

    if ok:
        print("All downloads finished. Run verify_models.py to validate file sizes/hashes.")
    else:
        print("Some downloads failed. Please retry or download manually.")


if __name__ == '__main__':
    main()