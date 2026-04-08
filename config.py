import os
import cv2

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, 'models')
DATA_DIR = os.path.join(BASE_DIR, 'data')

# YOLO Model Configuration
YOLO_WEIGHTS = os.path.join(MODEL_DIR, 'yolov3.weights')
YOLO_CONFIG = os.path.join(MODEL_DIR, 'yolov3.cfg')
COCO_NAMES = os.path.join(MODEL_DIR, 'coco.names')

# Detection Parameters
CONFIDENCE_THRESHOLD = 0.5
NMS_THRESHOLD = 0.4
INPUT_WIDTH = 608  # Must match width in yolov3.cfg
INPUT_HEIGHT = 608 # Must match height in yolov3.cfg

# Speed Calculation Parameters
PIXELS_PER_METER = 8.0  # Calibration: pixels per meter (adjust based on camera)
FPS = 30  # Frames per second of video
TIME_INTERVAL = 1.0  # Time interval for speed calculation (seconds)

# Vehicle Classes (from COCO dataset)
VEHICLE_CLASSES = ['car', 'truck', 'bus', 'motorbike']

# Display Settings
FONT = cv2.FONT_HERSHEY_SIMPLEX
FONT_SCALE = 0.6
FONT_THICKNESS = 2
BOX_COLOR = (0, 255, 0)  # Green
TEXT_COLOR = (255, 255, 255)  # White
SPEED_COLOR = (0, 0, 255)  # Red
LINE_COLOR = (255, 0, 0)  # Blue
LINE_THICKNESS = 2