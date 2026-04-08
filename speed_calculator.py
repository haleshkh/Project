import numpy as np
from scipy.spatial import distance as dist
from collections import OrderedDict
from config import PIXELS_PER_METER, FPS

class SpeedCalculator:
    def __init__(self):
        self.tracked_objects = OrderedDict()
        self.next_object_id = 0
        self.max_disappeared = 30  # Max frames to keep tracking disappeared object
        self.max_distance = 50  # Max distance for matching objects between frames
        
    def register(self, centroid):
        """Register a new object"""
        self.tracked_objects[self.next_object_id] = {
            'centroid': centroid,
            'positions': [centroid],
            'disappeared': 0,
            'speed': 0
        }
        self.next_object_id += 1
    
    def deregister(self, object_id):
        """Deregister an object"""
        del self.tracked_objects[object_id]
    
    def update(self, detections):
        """
        Update tracked objects with new detections
        Returns: dict of tracked objects with speeds
        """
        # If no detections, mark all as disappeared
        if len(detections) == 0:
            for object_id in list(self.tracked_objects.keys()):
                self.tracked_objects[object_id]['disappeared'] += 1
                
                if self.tracked_objects[object_id]['disappeared'] > self.max_disappeared:
                    self.deregister(object_id)
            
            return self.tracked_objects
        
        # Get centroids from detections
        input_centroids = np.array([d['center'] for d in detections])
        
        # If no objects being tracked, register all
        if len(self.tracked_objects) == 0:
            for centroid in input_centroids:
                self.register(centroid)
        
        else:
            # Match existing objects to new detections
            object_ids = list(self.tracked_objects.keys())
            object_centroids = np.array([self.tracked_objects[oid]['centroid'] 
                                        for oid in object_ids])
            
            # Compute distances between existing and new centroids
            D = dist.cdist(object_centroids, input_centroids)
            
            # Find minimum distance for each object
            rows = D.min(axis=1).argsort()
            cols = D.argmin(axis=1)[rows]
            
            used_rows = set()
            used_cols = set()
            
            for (row, col) in zip(rows, cols):
                if row in used_rows or col in used_cols:
                    continue
                
                if D[row, col] > self.max_distance:
                    continue
                
                object_id = object_ids[row]
                self.tracked_objects[object_id]['centroid'] = input_centroids[col]
                self.tracked_objects[object_id]['positions'].append(input_centroids[col])
                self.tracked_objects[object_id]['disappeared'] = 0
                
                # Calculate speed
                if len(self.tracked_objects[object_id]['positions']) >= 2:
                    speed = self.calculate_speed(self.tracked_objects[object_id]['positions'])
                    self.tracked_objects[object_id]['speed'] = speed
                
                used_rows.add(row)
                used_cols.add(col)
            
            # Register new objects
            unused_cols = set(range(D.shape[1])) - used_cols
            for col in unused_cols:
                self.register(input_centroids[col])
            
            # Mark disappeared objects
            unused_rows = set(range(D.shape[0])) - used_rows
            for row in unused_rows:
                object_id = object_ids[row]
                self.tracked_objects[object_id]['disappeared'] += 1
                
                if self.tracked_objects[object_id]['disappeared'] > self.max_disappeared:
                    self.deregister(object_id)
        
        return self.tracked_objects
    
    def calculate_speed(self, positions, window=10):
        """
        Calculate speed based on position history
        Returns: speed in km/h
        """
        if len(positions) < 2:
            return 0
        
        # Use last N positions for smoother speed calculation
        recent_positions = positions[-window:]
        
        if len(recent_positions) < 2:
            return 0
        
        # Calculate distance traveled in pixels
        distance_pixels = dist.euclidean(recent_positions[0], recent_positions[-1])
        
        # Convert to meters
        distance_meters = distance_pixels / PIXELS_PER_METER
        
        # Calculate time elapsed
        time_seconds = len(recent_positions) / FPS
        
        # Calculate speed (m/s to km/h)
        if time_seconds > 0:
            speed_ms = distance_meters / time_seconds
            speed_kmh = speed_ms * 3.6
            return round(speed_kmh, 2)
        
        return 0