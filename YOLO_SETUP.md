# Vehicle Detection - YOLOv3 Setup Instructions

## Required Files

You need two files in your `models/` directory:

1. YOLOv3 Weights (237MB):
   - Download from: https://pjreddie.com/media/files/yolov3.weights
   - Save as: `models/yolov3.weights`

2. YOLOv3 Configuration:
   - Download from: https://raw.githubusercontent.com/AlexeyAB/darknet/master/cfg/yolov3.cfg
   - Save as: `models/yolov3.cfg`
   - Or copy this compact version optimized for detection:
```ini
[net]
batch=1
subdivisions=1
width=416
height=416
channels=3
momentum=0.9
decay=0.0005
angle=0
saturation = 1.5
exposure = 1.5
hue=.1

learning_rate=0.001
burn_in=1000
max_batches = 500200
policy=steps
steps=400000,450000
scales=.1,.1

[convolutional]
batch_normalize=1
filters=32
size=3
stride=1
pad=1
activation=leaky

# ... (full config available in repository)

[yolo]
mask = 6,7,8
anchors = 10,13,  16,30,  33,23,  30,61,  62,45,  59,119,  116,90,  156,198,  373,326
classes=80
num=9
jitter=.3
ignore_thresh = .7
truth_thresh = 1
random=1
```

## Manual Download Steps

1. Create the models directory if it doesn't exist:
   ```powershell
   mkdir models  # if it doesn't exist
   ```

2. Download the weights file (237MB):
   - Visit: https://pjreddie.com/darknet/yolo/
   - Click "Download YOLOv3 weights" link
   - Save as `models/yolov3.weights`

3. Download the config file:
   - Visit: https://raw.githubusercontent.com/AlexeyAB/darknet/master/cfg/yolov3.cfg
   - Right-click, "Save As..."
   - Save as `models/yolov3.cfg`

## Verification

After downloading, verify:
1. `models/yolov3.weights` should be about 237MB
2. `models/yolov3.cfg` should be about 8KB
3. Run:
   ```powershell
   py main.py data/input/your_video.mp4
   ```

## Troubleshooting

If you see errors about "Unknown layer type" or "Assertion failed":
1. Make sure both files are downloaded completely
2. Try re-downloading if files are corrupted
3. Check file permissions
4. Verify the config file is a text file (not HTML)