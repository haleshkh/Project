# Project Report: Vehicle Speed Detection

Date: 2025-11-12

## Overview

This project detects vehicles in a video, tracks them frame-to-frame, and estimates their speeds using a YOLOv3 object detector and a simple centroid-based tracker.

Primary components:
- `main.py` — orchestration: open video, process frames, draw outputs, and write result video.
- `vehicle_detector.py` — loads YOLOv3 (Darknet) model via OpenCV DNN, runs inference, returns detections.
- `speed_calculator.py` — simple centroid tracker and speed estimator (pixels -> meters -> km/h).
- `utils.py` — drawing helpers and folder creation.
- `config.py` — model paths and configuration constants (confidence thresholds, input size, calibration values).
- `download_models.py` / `verify_models.py` / `SETUP_MODELS.md` / `YOLO_SETUP.md` — helpers and docs to obtain YOLO files.
- `models/` — holds `yolov3.weights`, `yolov3.cfg`, `coco.names`.
- `data/input` & `data/output` — input video(s) and output artifacts.

## File-by-file summary

- `main.py`
  - Validates OpenCV installed, creates output dirs, initializes `VehicleDetector` and `SpeedCalculator`.
  - Opens an input video, reads frames, obtains detections, updates tracker, draws boxes/speeds, writes output video and displays a window.
  - CLI: `python main.py <video_path>`

- `vehicle_detector.py`
  - Loads the YOLOv3 model with `cv2.dnn.readNetFromDarknet` using paths from `config.py`.
  - Converts frames to DNN blob and forwards through the network to get layer outputs.
  - Parses layer outputs into bounding boxes, confidences and class names and applies NMS.
  - Note: I vectorized detection parsing (replaced a slow loop calling `np.argmax` per detection) to improve performance and avoid hangs.

- `speed_calculator.py`
  - Keeps an OrderedDict of tracked objects, matches new detections to tracked centroids using Euclidean distance.
  - Calculates speed using recent position history, a PIXELS_PER_METER calibration, and FPS from `config.py`.

- `utils.py`
  - `draw_detections` draws bounding boxes, labels, speeds, and centers.
  - `create_output_dirs` ensures `data/input`, `data/output`, and `models/` exist.

- `config.py`
  - Holds constants: model paths, `INPUT_WIDTH`/`INPUT_HEIGHT` (608 by default), thresholds, `PIXELS_PER_METER`, `FPS`, colors and fonts.
  - Tweak `INPUT_WIDTH/HEIGHT` to 416 or 320 for faster but lower-quality results.

- `download_models.py` / `verify_models.py` / `SETUP_MODELS.md` / `YOLO_SETUP.md`
  - Tools and docs to download and verify the YOLO weight/config/names files.

- `requirements.txt`
  - Lists `opencv-python` and `scipy` (used for distance computations).

## How it runs (runtime flow)
1. `python main.py data/input/your_video.mp4`
2. `main.py` loads models and creates video writer.
3. For each frame:
   - `VehicleDetector.detect_vehicles(frame)` runs blobFromImage and DNN forward, returns a list of detections (bbox, class, confidence, center).
   - `SpeedCalculator.update(detections)` matches centroids, registers/deregisters objects, and updates speed estimates.
   - `draw_detections(...)` draws boxes and speed on the frame.
   - Frame is displayed and written to `data/output/output_video.avi`.

## Dependencies
- Python 3.x (project developed in a venv; prompt shows `(.venv)`).
- `opencv-python` (cv2)
- `scipy` (for distance computations)
- Optional (for PDF creation): `reportlab` (added by me for this report generation)

Install (recommended inside your venv):

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If you add report generation script, also:

```powershell
python -m pip install reportlab
```

## Notable fix applied
- Problem: Running on some videos the program hung in `np.argmax(scores)` inside a nested Python loop (slow and potentially blocking during many detections).
- Fix: Rewrote detection parsing in `vehicle_detector.py` to use NumPy vectorized argmax per output array and compute final confidence as objectness_score * class_score, then filter by threshold. This reduces Python-level looping and significantly improves throughput.

Files changed:
- `vehicle_detector.py` — vectorized parsing and confidence computation.

## Run examples
- Process a video file:

```powershell
python main.py data\input\one.mp4
```

- If `python` is not on PATH in PowerShell but your venv is present, run:

```powershell
.\.venv\Scripts\python.exe main.py data\input\one.mp4
```

## Troubleshooting
- "cv2 module not installed": run `python -m pip install opencv-python`.
- Model missing errors: ensure `models/yolov3.weights`, `models/yolov3.cfg`, and `models/coco.names` exist. Use `download_models.py` or follow `SETUP_MODELS.md`.
- If detection is slow: lower `INPUT_WIDTH`/`INPUT_HEIGHT` in `config.py` to 416 or 320.
- If NMS or class mapping issues occur, check that `coco.names` has 80 classes and matches the YOLO cfg.

## Suggestions & next steps
- Add a `README.md` with these run instructions and common fixes.
- Add a small unit test for `vehicle_detector.detect_vehicles` that runs on a single saved frame (or a synthetic image) to ensure outputs are structured correctly.
- Consider switching to a lighter model (YOLOv3-tiny or YOLOv4-tiny) for real-time performance on CPU.
- Optionally support GPU via OpenCV DNN CUDA backend (requires special OpenCV build).
- Add logging and better CLI flags (argparse) for input/output paths, confidence thresholds, and toggles for display vs headless.

---

Generated by the maintenance script on 2025-11-12.
