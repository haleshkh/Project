try:
    import cv2 # type: ignore
except ImportError:
    import sys
    msg = (
        "The 'cv2' module (OpenCV) is not installed.\n"
        "Install it by running:\n"
        "  py -m pip install --upgrade pip; py -m pip install opencv-python\n"
        "or install from the project's requirements file:\n"
        "  py -m pip install -r requirements.txt\n"
        "After installation, re-run this script."
    )
    print(msg)
    sys.exit(1)

import sys
from vehicle_detector import VehicleDetector
from speed_calculator import SpeedCalculator
from utils import draw_detections, create_output_dirs
from config import FPS

def main(video_path):
    # Create output directories
    create_output_dirs()
    
    # Initialize detector and speed calculator
    print("Initializing Vehicle Detector...")
    detector = VehicleDetector()
    speed_calc = SpeedCalculator()
    
    # Open video
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print(f"Error: Could not open video {video_path}")
        return
    
    # Get video properties
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    
    # Output video writer
    output_path = 'data/output/output_video.avi'
    fourcc = cv2.VideoWriter_fourcc(*'XVID')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    frame_count = 0
    
    print("Processing video...")
    print("Press 'q' to quit")
    
    while True:
        ret, frame = cap.read()
        
        if not ret:
            break
        
        frame_count += 1
        
        # Detect vehicles
        detections = detector.detect_vehicles(frame)
        
        # Update tracking and calculate speeds
        tracked_objects = speed_calc.update(detections)
        
        # Draw detections and speeds
        output_frame = draw_detections(frame, detections, tracked_objects)
        
        # Add frame info
        info_text = f"Frame: {frame_count} | Vehicles: {len(detections)}"
        cv2.putText(output_frame, info_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.7, (255, 255, 255), 2)
        
        # Write frame
        out.write(output_frame)
        
        # Display
        cv2.imshow('Vehicle Speed Detection', output_frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        
        if frame_count % 30 == 0:
            print(f"Processed {frame_count} frames...")
    
    # Release resources
    cap.release()
    out.release()
    cv2.destroyAllWindows()
    
    print(f"\\nProcessing complete!")
    print(f"Output saved to: {output_path}")
    print(f"Total frames processed: {frame_count}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py <video_path>")
        print("Example: python main.py data/input/traffic.mp4")
        sys.exit(1)
    
    video_path = sys.argv[1]
    main(video_path)