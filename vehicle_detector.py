import cv2
import numpy as np
from config import *  # make sure this defines YOLO_CONFIG, YOLO_WEIGHTS, COCO_NAMES, INPUT_WIDTH, INPUT_HEIGHT, CONFIDENCE_THRESHOLD, NMS_THRESHOLD, VEHICLE_CLASSES

class VehicleDetector:
    def __init__(self):
        # Load YOLO model
        self.net = cv2.dnn.readNetFromDarknet(YOLO_CONFIG, YOLO_WEIGHTS)
        self.net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
        self.net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)

        # Load class names
        try:
            with open(COCO_NAMES, 'r') as f:
                self.classes = [line.strip() for line in f.readlines()]
        except Exception as e:
            raise RuntimeError(f"Failed to read COCO names from {COCO_NAMES}: {e}")

        # Get output layer names
        # getUnconnectedOutLayersNames() requires OpenCV >= 4.4; fallback if needed:
        try:
            self.output_layers = self.net.getUnconnectedOutLayersNames()
        except AttributeError:
            # fallback for older OpenCV
            layer_ids = self.net.getUnconnectedOutLayers()
            layer_names = self.net.getLayerNames()
            self.output_layers = [layer_names[i - 1] for i in layer_ids.flatten()]

        print("Vehicle Detector initialized successfully!")

    def detect_vehicles(self, frame):
        """
        Detect vehicles in a frame using YOLOv3
        Returns: list of detections with bounding boxes and metadata
        """
        height, width = frame.shape[:2]

        # Prepare input blob
        blob = cv2.dnn.blobFromImage(frame, 1/255.0, (INPUT_WIDTH, INPUT_HEIGHT),
                                     swapRB=True, crop=False)

        # Forward pass
        self.net.setInput(blob)
        layer_outputs = self.net.forward(self.output_layers)

        # Initialize lists for detections
        boxes = []
        confidences = []
        class_ids = []

        # Process each output layer
        for output in layer_outputs:
            # Ensure we have a 2D numpy array of detections
            out = np.array(output)
            if out.size == 0:
                continue

            # Each detection: [center_x, center_y, w, h, obj_score, class_scores...]
            if out.ndim == 1:
                out = out.reshape(1, -1)

            # Scores start at index 5
            if out.shape[1] <= 5:
                continue

            scores = out[:, 5:]

            # Vectorized argmax & confidences (much faster than per-detection Python loops)
            try:
                class_idx_array = np.argmax(scores, axis=1)
                # class score for the chosen class
                class_score_arr = scores[np.arange(scores.shape[0]), class_idx_array]
                # multiply by objectness score (index 4) to get final detection confidence
                obj_scores = out[:, 4]
                confidences_arr = class_score_arr * obj_scores
            except Exception:
                # Fallback to safe per-row processing if something unexpected occurs
                class_idx_array = []
                confidences_arr = []
                for row in scores:
                    if row.size == 0:
                        class_idx_array.append(-1)
                        confidences_arr.append(0.0)
                    else:
                        ci = int(np.argmax(row))
                        class_idx_array.append(ci)
                        confidences_arr.append(float(row[ci]))
                class_idx_array = np.array(class_idx_array, dtype=int)
                confidences_arr = np.array(confidences_arr, dtype=float)

            # Filter detections by confidence threshold
            valid_idxs = np.where(confidences_arr > CONFIDENCE_THRESHOLD)[0]
            for idx in valid_idxs:
                class_id = int(class_idx_array[idx])
                confidence = float(confidences_arr[idx])

                # Protect index error
                if class_id < 0 or class_id >= len(self.classes):
                    continue

                class_name = self.classes[class_id]
                if class_name not in VEHICLE_CLASSES:
                    continue

                detection = out[idx]
                # Convert YOLO coords to pixel coords
                center_x = int(detection[0] * width)
                center_y = int(detection[1] * height)
                w = int(detection[2] * width)
                h = int(detection[3] * height)

                # Rectangle coordinates
                x = int(center_x - w / 2)
                y = int(center_y - h / 2)

                boxes.append([x, y, w, h])
                confidences.append(float(confidence))
                class_ids.append(class_id)

        detections = []
        if len(boxes) > 0:
            # NMSBoxes expects boxes as list of [x, y, w, h]
            indices = cv2.dnn.NMSBoxes(boxes, confidences, CONFIDENCE_THRESHOLD, NMS_THRESHOLD)
            # indices can have different shapes/types depending on OpenCV version
            if len(indices) > 0:
                flattened = indices.flatten() if hasattr(indices, "flatten") else [i[0] for i in indices]
                for i in flattened:
                    # extra safety: ensure index in range
                    if i < 0 or i >= len(boxes):
                        continue
                    x, y, w, h = boxes[i]
                    detections.append({
                        'bbox': (x, y, w, h),
                        'confidence': confidences[i],
                        'class_id': class_ids[i],
                        'class_name': self.classes[class_ids[i]],
                        'center': (x + w // 2, y + h // 2)
                    })

        return detections
