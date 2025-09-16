#!/usr/bin/env python3
"""
Sutraka AI Body Measurement Engine V2
With automatic height estimation - no manual input needed!
"""

import cv2
import mediapipe as mp
import numpy as np
import json
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from auto_height_estimator import AutoHeightEstimator

class SutrakaMeasurementEngineV2:
    def __init__(self):
        """Initialize MediaPipe pose estimation with auto-height"""
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=True,
            model_complexity=2,
            enable_segmentation=True,
            min_detection_confidence=0.8
        )
        self.mp_drawing = mp.solutions.drawing_utils
        self.height_estimator = AutoHeightEstimator()
        
        # Indian body type calibration factors
        self.indian_body_calibration = {
            'shoulder_to_chest_ratio': 0.85,
            'waist_to_hip_ratio': 0.88,
            'torso_length_factor': 1.12,
            'arm_length_factor': 1.08
        }
        
    def process_image_auto_height(self, image: np.ndarray, 
                                 gender: str = "female", 
                                 ethnicity: str = "indian") -> Dict:
        """Process image with automatic height estimation"""
        results = self.pose.process(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        
        if not results.pose_landmarks:
            return {"error": "No person detected in image"}
        
        # AUTO-ESTIMATE HEIGHT - No manual input needed! 🎉
        height_estimation = self.height_estimator.estimate_height_from_landmarks(
            results.pose_landmarks, image.shape, gender, ethnicity
        )
        
        estimated_height = height_estimation['estimated_height']
        
        # Calculate measurements using estimated height
        measurements = self._calculate_measurements(
            results.pose_landmarks, 
            image.shape, 
            estimated_height
        )
        
        # Add height estimation details
        measurements['height_estimation'] = height_estimation
        measurements['auto_estimated_height'] = estimated_height
        
        # Add analysis metadata
        measurements['analysis'] = {
            'timestamp': datetime.now().isoformat(),
            'confidence': self._calculate_confidence(results),
            'image_quality': self._assess_image_quality(image),
            'pose_detected': True,
            'auto_height_used': True,
            'height_confidence': height_estimation['confidence']
        }
        
        return measurements
    
    def _calculate_measurements(self, landmarks, image_shape: Tuple, height_cm: float) -> Dict:
        """Calculate detailed body measurements using estimated height"""
        h, w = image_shape[:2]
        
        # Extract key landmarks
        pose_landmarks = landmarks.landmark
        
        # Key body points (normalized coordinates)
        left_shoulder = pose_landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER]
        right_shoulder = pose_landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER]
        left_hip = pose_landmarks[self.mp_pose.PoseLandmark.LEFT_HIP]
        right_hip = pose_landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP]
        
        # Calculate pixel distances
        shoulder_width_px = abs(left_shoulder.x - right_shoulder.x) * w
        hip_width_px = abs(left_hip.x - right_hip.x) * w
        torso_height_px = abs((left_shoulder.y + right_shoulder.y)/2 - (left_hip.y + right_hip.y)/2) * h
        
        # Scale to real measurements using estimated height
        full_body_height_px = h * 0.85  # Assume person takes ~85% of image height
        scale_factor = height_cm / full_body_height_px
        
        # Apply Indian body type calibration
        cal = self.indian_body_calibration
        
        measurements = {
            'shoulders': shoulder_width_px * scale_factor,
            'chest': shoulder_width_px * scale_factor * cal['shoulder_to_chest_ratio'],
            'waist': hip_width_px * scale_factor * cal['waist_to_hip_ratio'] * 0.75,
            'hips': hip_width_px * scale_factor,
            'torso_length': torso_height_px * scale_factor * cal['torso_length_factor'],
            'estimated_height': height_cm,
        }
        
        # Add clothing-specific measurements
        measurements.update(self._calculate_clothing_measurements(measurements))
        
        return measurements
    
    def _calculate_clothing_measurements(self, base_measurements: Dict) -> Dict:
        """Calculate clothing-specific measurements"""
        return {
            # Indian ethnic wear measurements
            'kurti_length': base_measurements['torso_length'] * 1.4,
            'salwar_waist': base_measurements['waist'] * 1.15,
            'dupatta_width': base_measurements['shoulders'] * 2.5,
            
            # Western wear measurements  
            'shirt_chest': base_measurements['chest'] * 1.05,
            'pant_waist': base_measurements['waist'] * 1.02,
            'jacket_shoulders': base_measurements['shoulders'] * 1.08,
        }
    
    def _calculate_confidence(self, results) -> float:
        """Calculate measurement confidence score"""
        if not results.pose_landmarks:
            return 0.0
        
        # Check visibility of key landmarks
        key_landmarks = [11, 12, 23, 24]  # Shoulders and hips
        visible_count = sum(1 for i in key_landmarks 
                          if results.pose_landmarks.landmark[i].visibility > 0.7)
        
        return (visible_count / len(key_landmarks)) * 100
    
    def _assess_image_quality(self, image: np.ndarray) -> Dict:
        """Assess image quality for measurement accuracy"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Calculate sharpness (Laplacian variance)
        sharpness = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        # Calculate brightness
        brightness = np.mean(gray)
        
        return {
            'sharpness': float(sharpness),
            'brightness': float(brightness),
            'resolution': f"{image.shape[1]}x{image.shape[0]}",
            'quality_score': min(100, (sharpness / 100) * 50 + (brightness / 255) * 50)
        }

def main():
    """Test the V2 measurement engine with auto-height"""
    engine = SutrakaMeasurementEngineV2()
    
    print("🧵 Sutraka AI Measurement Engine V2 (Auto-Height)")
    print("=" * 55)
    print("✨ NEW: No need to input height - we estimate it automatically!")
    print("📸 Upload a photo and get instant measurements")
    
if __name__ == "__main__":
    main()
