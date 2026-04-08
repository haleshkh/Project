import cv2
from config import *

def draw_detections(frame, detections, tracked_objects):
    """
        Draw bounding boxes and speed on frame
        """
    for detection in detections:
        x, y, w, h = detection['bbox']
        center = detection['center']
        class_name = detection['class_name']
        confidence = detection['confidence']
        
        # Find corresponding tracked object
        speed = 0
        for obj_id, obj_data in tracked_objects.items():
            obj_center = obj_data['centroid']
            if abs(obj_center[0] - center[0]) < 20 and abs(obj_center[1] - center[1]) < 20:
                speed = obj_data['speed']
                break
        
        # Draw bounding box
        cv2.rectangle(frame, (x, y), (x + w, y + h), BOX_COLOR, 2)
        
        # Draw label
        label = f"{class_name}: {confidence:.2f}"
        cv2.putText(frame, label, (x, y - 10), FONT, FONT_SCALE, TEXT_COLOR, FONT_THICKNESS)
        
        # Draw speed
        if speed > 0:
            speed_text = f"Speed: {speed} km/h"
            cv2.putText(frame, speed_text, (x, y + h + 25), FONT, FONT_SCALE, SPEED_COLOR, FONT_THICKNESS)
        
        # Draw center point
        cv2.circle(frame, center, 4, (0, 255, 255), -1)
    
    return frame

def create_output_dirs():
    """Create necessary output directories"""
    import os
    os.makedirs('data/input', exist_ok=True)
    os.makedirs('data/output', exist_ok=True)
    os.makedirs('models', exist_ok=True)