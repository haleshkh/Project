# Vehicle Speed Detection - Model Setup

## Missing YOLOv3 Weights File

The project requires the YOLOv3 weights file (237MB) which needs to be downloaded manually:

1. Download the weights file from:
   https://pjreddie.com/media/files/yolov3.weights

2. Place the downloaded file in:
   ./models/yolov3.weights

## Alternative Download Methods

If the download link doesn't work, try:

1. Using wget (if available):
   ```
   wget https://pjreddie.com/media/files/yolov3.weights -O models/yolov3.weights
   ```

2. Using Python:
   ```python
   import urllib.request
   url = 'https://pjreddie.com/media/files/yolov3.weights'
   urllib.request.urlretrieve(url, 'models/yolov3.weights')
   ```

3. Using a browser:
   - Visit: https://pjreddie.com/darknet/yolo/
   - Find the "Download" section
   - Click the "YOLOv3 weights" link
   - Move the downloaded file to the models/ folder

## Verification

To verify the file is correct:
1. The file should be approximately 237MB
2. Place it in the models/ directory
3. Run the detection script:
   ```
   py main.py data/input/your_video.mp4
   ```

## Help

If you continue having issues:
1. Check file permissions
2. Ensure the models/ directory exists
3. Try downloading to a temporary location first
4. Contact support with any error messages

Note: The other required files (yolov3.cfg and coco.names) have been set up automatically.