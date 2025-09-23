import cv2
import mediapipe as mp
import numpy as np
from typing import Dict, List, Tuple, Optional
import base64
from PIL import Image
import io
import math
import logging

class MultiAngleMeasurement:
    """
    Enhanced measurement system using multiple photo angles
    for improved accuracy and consistency
    """
    
    def __init__(self):
        # Initialize MediaPipe with highest accuracy
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=True,
            model_complexity=2,
            enable_segmentation=True,
            min_detection_confidence=0.8,
            min_tracking_confidence=0.8
        )
        
        # Enhanced calibration factors based on angle
        self.calibration_factors = {
            'front_view': {
                'chest_multiplier': 1.35,
                'waist_multiplier': 1.25,
                'hip_multiplier': 1.05,
                'shoulder_multiplier': 1.02,
                'height_multiplier': 1.0
            },
            'side_view': {
                'chest_multiplier': 1.20,  # Different perspective
                'waist_multiplier': 1.15,
                'torso_depth_multiplier': 1.10,
                'height_multiplier': 1.0
            }
        }
        
        # Body type specific adjustments
        self.body_type_adjustments = {
            'athletic': {'chest': 1.02, 'waist': 0.98, 'hips': 1.01},
            'average': {'chest': 1.00, 'waist': 1.00, 'hips': 1.00},
            'curvy': {'chest': 1.01, 'waist': 1.05, 'hips': 0.98},
            'slim': {'chest': 0.98, 'waist': 1.02, 'hips': 1.01}
        }
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)

    def process_multiple_photos(self, photos: List[Dict]) -> Dict:
        """
        Process multiple photos for enhanced accuracy
        photos: [{'image_data': base64_string, 'angle': 'front'/'side', 'quality_score': float}]
        """
        measurements_by_angle = {}
        confidence_by_angle = {}
        
        for photo in photos:
            try:
                angle = photo.get('angle', 'front')
                image_data = photo.get('image_data')
                
                # Process single photo
                result = self.process_single_photo(image_data, angle)
                
                if result['success']:
                    measurements_by_angle[angle] = result['measurements']
                    confidence_by_angle[angle] = result['confidence']
                    
            except Exception as e:
                self.logger.error(f"Failed to process {angle} photo: {str(e)}")
        
        # Cross-validate and merge measurements
        final_measurements = self.cross_validate_measurements(measurements_by_angle, confidence_by_angle)
        
        return final_measurements

    def process_single_photo(self, image_data: str, angle: str = 'front') -> Dict:
        """Process single photo with angle-specific calibration"""
        try:
            # Decode and process image
            cv_image = self.decode_image(image_data)
            
            # Enhance image quality
            enhanced_image = self.enhance_image_quality(cv_image)
            
            # MediaPipe processing
            rgb_image = cv2.cvtColor(enhanced_image, cv2.COLOR_BGR2RGB)
            results = self.pose.process(rgb_image)
            
            if not results.pose_landmarks:
                return {'success': False, 'error': 'No pose detected'}
            
            # Extract landmarks
            key_points = self.extract_landmarks(results, enhanced_image.shape)
            
            if not key_points:
                return {'success': False, 'error': 'Insufficient landmarks'}
            
            # Calculate measurements with angle-specific calibration
            measurements = self.calculate_measurements_by_angle(key_points, angle)
            
            # Calculate confidence
            confidence = self.calculate_measurement_confidence(key_points, enhanced_image)
            
            return {
                'success': True,
                'measurements': measurements,
                'confidence': confidence,
                'angle': angle,
                'landmarks_count': len(key_points)
            }
            
        except Exception as e:
            self.logger.error(f"Photo processing failed: {str(e)}")
            return {'success': False, 'error': str(e)}

    def cross_validate_measurements(self, measurements_by_angle: Dict, confidence_by_angle: Dict) -> Dict:
        """Cross-validate measurements from multiple angles"""
        
        if not measurements_by_angle:
            return self.get_fallback_measurements()
        
        # If we have both front and side views
        if 'front' in measurements_by_angle and 'side' in measurements_by_angle:
            return self.merge_front_side_measurements(
                measurements_by_angle['front'],
                measurements_by_angle['side'],
                confidence_by_angle.get('front', 0.7),
                confidence_by_angle.get('side', 0.7)
            )
        
        # If we have only one angle, use it but with adjusted confidence
        elif 'front' in measurements_by_angle:
            measurements = measurements_by_angle['front'].copy()
            measurements['confidence_score'] = min(0.85, confidence_by_angle.get('front', 0.7))
            measurements['validation_level'] = 'single_angle'
            return self.format_final_result(measurements, 'front_only')
            
        elif 'side' in measurements_by_angle:
            # Side view only - estimate front measurements
            measurements = self.estimate_from_side_view(measurements_by_angle['side'])
            measurements['confidence_score'] = min(0.80, confidence_by_angle.get('side', 0.7))
            measurements['validation_level'] = 'side_estimated'
            return self.format_final_result(measurements, 'side_only')
        
        return self.get_fallback_measurements()

    def merge_front_side_measurements(self, front: Dict, side: Dict, front_conf: float, side_conf: float) -> Dict:
        """Merge measurements from front and side views with confidence weighting"""
        
        merged = {}
        
        # Measurements best from front view
        front_priority = ['chest', 'shoulder_width', 'hips']
        
        # Measurements best from side view  
        side_priority = ['waist', 'torso_depth']
        
        # Height can come from either (use higher confidence)
        if front_conf > side_conf:
            merged['height'] = front.get('height', 68.0)
        else:
            merged['height'] = side.get('height', 68.0)
        
        # Use front view for front-priority measurements
        for measurement in front_priority:
            if measurement in front:
                merged[measurement] = front[measurement]
        
        # Use side view for side-priority measurements
        for measurement in side_priority:
            if measurement in side:
                merged[measurement] = side[measurement]
            elif measurement == 'waist':
                # Estimate waist from front chest/hip ratio
                merged['waist'] = self.estimate_waist_from_front(front)
        
        # Cross-validate arm length (use average if both available)
        front_arm = front.get('arm_length', 0)
        side_arm = side.get('arm_length', 0)
        
        if front_arm > 0 and side_arm > 0:
            # Weight by confidence
            merged['arm_length'] = (front_arm * front_conf + side_arm * side_conf) / (front_conf + side_conf)
        elif front_arm > 0:
            merged['arm_length'] = front_arm
        elif side_arm > 0:
            merged['arm_length'] = side_arm
        else:
            merged['arm_length'] = 25.0  # Fallback
        
        # Combined confidence (higher when we have both angles)
        merged['confidence_score'] = min(0.95, (front_conf + side_conf) / 2 + 0.1)  # Bonus for multi-angle
        merged['validation_level'] = 'multi_angle'
        
        return self.format_final_result(merged, 'multi_angle_validated')

    def calculate_measurements_by_angle(self, key_points: Dict, angle: str) -> Dict:
        """Calculate measurements with angle-specific calibration"""
        
        if angle not in self.calibration_factors:
            angle = 'front_view'  # Default fallback
        
        calibration = self.calibration_factors[angle]
        
        # Get image dimensions for scaling
        height, width = 480, 640  # Reference dimensions
        
        # Calculate body height for scaling
        if 'nose' in key_points and ('left_ankle' in key_points or 'right_ankle' in key_points):
            nose_y = key_points['nose']['y']
            ankle_y = key_points.get('left_ankle', key_points.get('right_ankle', {'y': nose_y + 400}))['y']
            body_height_px = abs(ankle_y - nose_y)
            scale_factor = 68.0 / body_height_px if body_height_px > 0 else 1.0
        else:
            scale_factor = 1.0
        
        measurements = {}
        
        # Height (reliable from any angle)
        measurements['height'] = body_height_px * scale_factor * calibration['height_multiplier']
        
        if angle == 'front_view' or angle == 'front':
            # Front view measurements
            if 'left_shoulder' in key_points and 'right_shoulder' in key_points:
                shoulder_width_px = abs(key_points['left_shoulder']['x'] - key_points['right_shoulder']['x'])
                measurements['shoulder_width'] = shoulder_width_px * scale_factor * calibration['shoulder_multiplier']
                measurements['chest'] = shoulder_width_px * scale_factor * calibration['chest_multiplier']
            
            if 'left_hip' in key_points and 'right_hip' in key_points:
                hip_width_px = abs(key_points['left_hip']['x'] - key_points['right_hip']['x'])
                measurements['hips'] = hip_width_px * scale_factor * calibration['hip_multiplier']
            
            # Estimate waist from chest/hip relationship
            if 'chest' in measurements and 'hips' in measurements:
                measurements['waist'] = (measurements['chest'] + measurements['hips']) / 2 * 0.85
        
        elif angle == 'side_view' or angle == 'side':
            # Side view measurements
            if 'left_shoulder' in key_points and 'left_hip' in key_points:
                torso_depth_px = abs(key_points['left_shoulder']['x'] - key_points['left_hip']['x'])
                measurements['torso_depth'] = torso_depth_px * scale_factor * calibration.get('torso_depth_multiplier', 1.0)
            
            # Estimate chest from side profile
            if 'torso_depth' in measurements:
                measurements['chest'] = measurements['torso_depth'] * 2.8  # Rough chest circumference estimate
        
        # Arm length (works from any angle)
        arm_length = self.calculate_arm_length(key_points, scale_factor)
        if arm_length > 0:
            measurements['arm_length'] = arm_length
        
        return measurements

    def calculate_arm_length(self, key_points: Dict, scale_factor: float) -> float:
        """Calculate arm length with improved accuracy"""
        try:
            # Try left arm first
            if all(key in key_points for key in ['left_shoulder', 'left_elbow', 'left_wrist']):
                shoulder = key_points['left_shoulder']
                elbow = key_points['left_elbow']
                wrist = key_points['left_wrist']
                
                upper_arm = self.calculate_distance(shoulder, elbow)
                forearm = self.calculate_distance(elbow, wrist)
                
                return (upper_arm + forearm) * scale_factor * 1.15  # Calibrated multiplier
            
            # Try right arm
            elif all(key in key_points for key in ['right_shoulder', 'right_elbow', 'right_wrist']):
                shoulder = key_points['right_shoulder']
                elbow = key_points['right_elbow']
                wrist = key_points['right_wrist']
                
                upper_arm = self.calculate_distance(shoulder, elbow)
                forearm = self.calculate_distance(elbow, wrist)
                
                return (upper_arm + forearm) * scale_factor * 1.15
            
            return 0
            
        except Exception:
            return 0

    def calculate_distance(self, point1: Dict, point2: Dict) -> float:
        """Calculate Euclidean distance between points"""
        dx = point1['x'] - point2['x']
        dy = point1['y'] - point2['y']
        return math.sqrt(dx*dx + dy*dy)

    def decode_image(self, image_data: str) -> np.ndarray:
        """Decode base64 image to OpenCV format"""
        if image_data.startswith('data:image'):
            image_data = image_data.split(',')[1]
        
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))
        return cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

    def enhance_image_quality(self, cv_image: np.ndarray) -> np.ndarray:
        """Basic image enhancement"""
        # Convert to LAB for better contrast enhancement
        lab = cv2.cvtColor(cv_image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # Apply CLAHE to L channel
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        l = clahe.apply(l)
        
        # Merge and convert back
        enhanced = cv2.merge([l, a, b])
        return cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)

    def extract_landmarks(self, results, image_shape) -> Dict:
        """Extract key landmarks from MediaPipe results"""
        if not results.pose_landmarks:
            return {}
        
        landmarks = results.pose_landmarks.landmark
        height, width = image_shape[:2]
        
        key_points = {}
        landmark_mapping = {
            'nose': 0,
            'left_shoulder': 11, 'right_shoulder': 12,
            'left_elbow': 13, 'right_elbow': 14,
            'left_wrist': 15, 'right_wrist': 16,
            'left_hip': 23, 'right_hip': 24,
            'left_knee': 25, 'right_knee': 26,
            'left_ankle': 27, 'right_ankle': 28
        }
        
        for name, idx in landmark_mapping.items():
            landmark = landmarks[idx]
            if landmark.visibility > 0.5:  # Confidence threshold
                key_points[name] = {
                    'x': landmark.x * width,
                    'y': landmark.y * height,
                    'visibility': landmark.visibility
                }
        
        return key_points

    def calculate_measurement_confidence(self, key_points: Dict, image: np.ndarray) -> float:
        """Calculate confidence score for measurements"""
        if not key_points:
            return 0.3
        
        # Base confidence from landmark visibility
        visibilities = [point['visibility'] for point in key_points.values()]
        avg_visibility = sum(visibilities) / len(visibilities)
        
        # Bonus for having key landmarks
        key_landmarks = ['nose', 'left_shoulder', 'right_shoulder', 'left_hip', 'right_hip']
        key_present = sum(1 for key in key_landmarks if key in key_points)
        completeness_bonus = key_present / len(key_landmarks) * 0.2
        
        return min(0.95, avg_visibility + completeness_bonus)

    def estimate_waist_from_front(self, front_measurements: Dict) -> float:
        """Estimate waist measurement from front view data"""
        chest = front_measurements.get('chest', 36)
        hips = front_measurements.get('hips', 38)
        
        # Waist is typically 85% of average of chest and hips
        return (chest + hips) / 2 * 0.85

    def format_final_result(self, measurements: Dict, method: str) -> Dict:
        """Format final measurement result"""
        # Ensure all required measurements are present
        defaults = {
            'chest': 36.0,
            'waist': 30.0,
            'hips': 37.0,
            'shoulder_width': 17.0,
            'arm_length': 25.0,
            'height': 68.0,
            'confidence_score': 0.7
        }
        
        for key, default_value in defaults.items():
            if key not in measurements or measurements[key] <= 0:
                measurements[key] = default_value
        
        # Round measurements
        for key in ['chest', 'waist', 'hips', 'shoulder_width', 'arm_length', 'height']:
            measurements[key] = round(measurements[key], 1)
        
        measurements['processing_method'] = method
        measurements['measurement_quality'] = 'high' if measurements['confidence_score'] > 0.9 else 'medium'
        
        return {
            'success': True,
            'measurements': measurements,
            'processing_info': {
                'method': method,
                'multi_angle': 'multi_angle' in method,
                'confidence_level': 'high' if measurements['confidence_score'] > 0.9 else 'medium'
            }
        }

    def get_fallback_measurements(self) -> Dict:
        """Fallback measurements when processing fails"""
        return self.format_final_result({
            'chest': 36.0,
            'waist': 30.0,
            'hips': 37.0,
            'shoulder_width': 17.0,
            'arm_length': 25.0,
            'height': 68.0,
            'confidence_score': 0.3
        }, 'fallback')
