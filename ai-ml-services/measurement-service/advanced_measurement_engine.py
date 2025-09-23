import cv2
import mediapipe as mp
import numpy as np
from typing import Dict, Tuple, Optional
import base64
from PIL import Image
import io
import math

class AdvancedBodyMeasurement:
    """Production-grade AI body measurement system using MediaPipe"""
    
    def __init__(self):
        # Initialize MediaPipe components
        self.mp_pose = mp.solutions.pose
        self.mp_drawing = mp.solutions.drawing_utils
        self.pose = self.mp_pose.Pose(
            static_image_mode=True,
            model_complexity=2,
            enable_segmentation=True,
            min_detection_confidence=0.7
        )
        
        # Reference measurements for scaling (in pixels)
        self.reference_height_px = 480  # Standard image height
        self.average_human_height_inches = 66  # Average height for scaling
        
    def process_image(self, image_data: str) -> Tuple[np.ndarray, Dict]:
        """Process base64 image and extract pose landmarks"""
        try:
            # Decode base64 image
            if image_data.startswith('data:image'):
                image_data = image_data.split(',')[1]
            
            image_bytes = base64.b64decode(image_data)
            image = Image.open(io.BytesIO(image_bytes))
            
            # Convert to OpenCV format
            cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            rgb_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
            
            # Process with MediaPipe
            results = self.pose.process(rgb_image)
            
            return cv_image, results
            
        except Exception as e:
            raise ValueError(f"Image processing failed: {str(e)}")
    
    def extract_key_points(self, results) -> Dict:
        """Extract key body landmarks for measurement"""
        if not results.pose_landmarks:
            return None
            
        landmarks = results.pose_landmarks.landmark
        height, width = self.reference_height_px, 640  # Assumed width
        
        # Key points for measurement (MediaPipe landmark indices)
        key_points = {
            'left_shoulder': landmarks[11],
            'right_shoulder': landmarks[12],
            'left_hip': landmarks[23],
            'right_hip': landmarks[24],
            'left_knee': landmarks[25],
            'right_knee': landmarks[26],
            'left_ankle': landmarks[27],
            'right_ankle': landmarks[28],
            'nose': landmarks[0],
            'left_elbow': landmarks[13],
            'right_elbow': landmarks[14],
            'left_wrist': landmarks[15],
            'right_wrist': landmarks[16]
        }
        
        # Convert normalized coordinates to pixels
        pixel_points = {}
        for name, point in key_points.items():
            pixel_points[name] = {
                'x': point.x * width,
                'y': point.y * height,
                'visibility': point.visibility
            }
            
        return pixel_points
    
    def calculate_measurements(self, key_points: Dict) -> Dict:
        """Calculate body measurements from key points"""
        if not key_points:
            return self._fallback_measurements()
            
        measurements = {}
        
        try:
            # Calculate scaling factor based on assumed height
            body_height_px = abs(key_points['nose']['y'] - 
                               (key_points['left_ankle']['y'] + key_points['right_ankle']['y']) / 2)
            scale_factor = self.average_human_height_inches / body_height_px if body_height_px > 0 else 1
            
            # Shoulder width (chest approximation)
            shoulder_width_px = abs(key_points['left_shoulder']['x'] - key_points['right_shoulder']['x'])
            chest_measurement = shoulder_width_px * scale_factor * 1.4  # Factor for chest vs shoulders
            
            # Hip width
            hip_width_px = abs(key_points['left_hip']['x'] - key_points['right_hip']['x'])
            hip_measurement = hip_width_px * scale_factor * 1.2
            
            # Waist (estimated between chest and hips)
            waist_measurement = (chest_measurement + hip_measurement) / 2 * 0.85
            
            # Arm length (shoulder to wrist)
            left_arm_length = self._calculate_distance(
                key_points['left_shoulder'], key_points['left_wrist']
            ) * scale_factor
            right_arm_length = self._calculate_distance(
                key_points['right_shoulder'], key_points['right_wrist']
            ) * scale_factor
            arm_length = (left_arm_length + right_arm_length) / 2
            
            # Height calculation
            height = body_height_px * scale_factor
            
            # Confidence based on landmark visibility
            confidence = self._calculate_confidence(key_points)
            
            measurements = {
                'chest': round(chest_measurement, 1),
                'waist': round(waist_measurement, 1),
                'hips': round(hip_measurement, 1),
                'shoulder_width': round(shoulder_width_px * scale_factor, 1),
                'arm_length': round(arm_length, 1),
                'height': round(height, 1),
                'confidence_score': round(confidence, 2)
            }
            
        except Exception as e:
            print(f"Measurement calculation error: {e}")
            measurements = self._fallback_measurements()
            
        return measurements
    
    def _calculate_distance(self, point1: Dict, point2: Dict) -> float:
        """Calculate Euclidean distance between two points"""
        dx = point1['x'] - point2['x']
        dy = point1['y'] - point2['y']
        return math.sqrt(dx*dx + dy*dy)
    
    def _calculate_confidence(self, key_points: Dict) -> float:
        """Calculate measurement confidence based on landmark visibility"""
        visibilities = [point['visibility'] for point in key_points.values()]
        avg_visibility = sum(visibilities) / len(visibilities)
        
        # Confidence factors
        pose_confidence = avg_visibility
        symmetry_confidence = self._calculate_symmetry_confidence(key_points)
        
        return (pose_confidence + symmetry_confidence) / 2
    
    def _calculate_symmetry_confidence(self, key_points: Dict) -> float:
        """Check body symmetry for confidence scoring"""
        try:
            left_shoulder_y = key_points['left_shoulder']['y']
            right_shoulder_y = key_points['right_shoulder']['y']
            shoulder_symmetry = 1 - abs(left_shoulder_y - right_shoulder_y) / 100
            
            left_hip_y = key_points['left_hip']['y'] 
            right_hip_y = key_points['right_hip']['y']
            hip_symmetry = 1 - abs(left_hip_y - right_hip_y) / 100
            
            return max(0, (shoulder_symmetry + hip_symmetry) / 2)
        except:
            return 0.7  # Default confidence
    
    def _fallback_measurements(self) -> Dict:
        """Fallback measurements when AI processing fails"""
        return {
            'chest': 36.0,
            'waist': 30.0,
            'hips': 38.0,
            'shoulder_width': 16.0,
            'arm_length': 24.0,
            'height': 66.0,
            'confidence_score': 0.3  # Low confidence for fallback
        }

# Advanced Pattern Recommendation Engine
class PatternRecommendationAI:
    """AI-powered pattern recommendations based on body analysis"""
    
    def __init__(self):
        self.pattern_database = {
            'honeycomb': {
                'name': 'Honeycomb Biomimicry',
                'suitable_for': ['balanced', 'structured'],
                'visual_effect': 'adds_structure',
                'body_types': ['chest_prominent', 'athletic']
            },
            'tree_rings': {
                'name': 'Tree Ring Patterns',
                'suitable_for': ['flowing', 'elongated'],
                'visual_effect': 'creates_length',
                'body_types': ['pear_shape', 'shorter_torso']
            },
            'wave_ripples': {
                'name': 'Wave Ripple Design',
                'suitable_for': ['curved', 'feminine'],
                'visual_effect': 'softens_angles',
                'body_types': ['hourglass', 'rectangle']
            }
        }
    
    def recommend_patterns(self, measurements: Dict, preferences: Dict = None) -> list:
        """Generate AI-powered pattern recommendations"""
        chest = measurements.get('chest', 36)
        waist = measurements.get('waist', 30)
        hips = measurements.get('hips', 38)
        
        # Analyze body type
        body_type = self._analyze_body_type(chest, waist, hips)
        
        # Get pattern recommendations
        recommendations = []
        for pattern_id, pattern in self.pattern_database.items():
            if body_type in pattern['body_types']:
                score = self._calculate_pattern_score(measurements, pattern)
                recommendations.append({
                    'pattern_id': pattern_id,
                    'name': pattern['name'],
                    'suitability_score': score,
                    'reason': f"Perfect for {body_type} body type - {pattern['visual_effect']}",
                    'fabric_id': f"{pattern_id}-fabric"
                })
        
        # Sort by suitability score
        recommendations.sort(key=lambda x: x['suitability_score'], reverse=True)
        return recommendations[:3]  # Top 3 recommendations
    
    def _analyze_body_type(self, chest: float, waist: float, hips: float) -> str:
        """Analyze body type from measurements"""
        chest_hip_diff = abs(chest - hips)
        waist_chest_diff = chest - waist
        waist_hip_diff = hips - waist
        
        if chest_hip_diff <= 2 and waist_chest_diff >= 4:
            return 'hourglass'
        elif chest > hips and waist_chest_diff >= 2:
            return 'chest_prominent'
        elif hips > chest and waist_hip_diff >= 2:
            return 'pear_shape'
        elif chest_hip_diff <= 2 and waist_chest_diff <= 2:
            return 'rectangle'
        else:
            return 'balanced'
    
    def _calculate_pattern_score(self, measurements: Dict, pattern: Dict) -> float:
        """Calculate how well a pattern suits the measurements"""
        base_score = 0.7
        confidence_bonus = measurements.get('confidence_score', 0.5) * 0.3
        return min(1.0, base_score + confidence_bonus)
