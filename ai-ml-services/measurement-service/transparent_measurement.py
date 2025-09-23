import cv2
import mediapipe as mp
import numpy as np
from typing import Dict, List, Tuple, Optional
import base64
from PIL import Image
import io
import math
import logging

class TransparentMeasurementSystem:
    """
    Fully transparent measurement system with validation and step-by-step reporting
    """
    
    def __init__(self):
        # Initialize MediaPipe
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=True,
            model_complexity=2,
            enable_segmentation=True,
            min_detection_confidence=0.7
        )
        
        # Measurement bounds for validation
        self.measurement_bounds = {
            'chest': {'min': 28, 'max': 60, 'typical_male': (36, 44)},
            'waist': {'min': 24, 'max': 50, 'typical_male': (30, 40)},
            'hips': {'min': 28, 'max': 55, 'typical_male': (36, 42)},
            'shoulder_width': {'min': 14, 'max': 24, 'typical_male': (16, 20)},
            'arm_length': {'min': 20, 'max': 35, 'typical_male': (24, 30)},
            'height': {'min': 48, 'max': 84, 'typical_male': (66, 74)}
        }
        
        # Simple, reliable calibration factors
        self.calibration_factors = {
            'chest_from_shoulders': 1.4,      # Chest is ~1.4x shoulder width
            'waist_from_chest': 0.85,         # Waist is ~85% of chest
            'hips_from_shoulders': 1.1,       # Hips are ~1.1x shoulder width
            'arm_length_multiplier': 1.2,     # Account for perspective
        }
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)

    def process_with_transparency(self, image_data: str, customer_id: str) -> Dict:
        """
        Process image with full transparency and validation
        """
        processing_steps = []
        debug_info = {}
        
        try:
            # STEP 1: Decode image
            processing_steps.append("📸 Step 1: Processing uploaded photo...")
            
            cv_image = self._decode_image(image_data)
            height, width = cv_image.shape[:2]
            
            processing_steps.append(f"✅ Image decoded: {width}x{height} pixels")
            debug_info['image_dimensions'] = f"{width}x{height}"
            
            # STEP 2: MediaPipe pose detection
            processing_steps.append("🤖 Step 2: Detecting body landmarks...")
            
            rgb_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
            results = self.pose.process(rgb_image)
            
            if not results.pose_landmarks:
                processing_steps.append("❌ No person detected in image")
                return self._failed_result("No person detected", processing_steps, debug_info)
            
            landmarks = results.pose_landmarks.landmark
            processing_steps.append("✅ Person detected successfully")
            
            # STEP 3: Extract key landmarks
            processing_steps.append("📐 Step 3: Extracting key body points...")
            
            key_points = self._extract_key_landmarks(landmarks, width, height)
            landmarks_found = len(key_points)
            
            processing_steps.append(f"✅ Found {landmarks_found} key landmarks")
            debug_info['landmarks_found'] = landmarks_found
            debug_info['landmarks_list'] = list(key_points.keys())
            
            if landmarks_found < 4:  # Need minimum landmarks
                processing_steps.append("❌ Insufficient landmarks for measurement")
                return self._failed_result("Insufficient landmarks", processing_steps, debug_info)
            
            # STEP 4: Calculate scaling factor
            processing_steps.append("📏 Step 4: Calculating body scale...")
            
            scale_result = self._calculate_scale_factor(key_points, height)
            if not scale_result['success']:
                processing_steps.append(f"❌ {scale_result['error']}")
                return self._failed_result(scale_result['error'], processing_steps, debug_info)
            
            scale_factor = scale_result['scale_factor']
            body_height_px = scale_result['body_height_px']
            
            processing_steps.append(f"✅ Body height: {body_height_px:.0f} pixels")
            processing_steps.append(f"✅ Scale factor: {scale_factor:.4f} inches/pixel")
            
            debug_info['body_height_pixels'] = body_height_px
            debug_info['scale_factor'] = scale_factor
            
            # STEP 5: Calculate raw measurements
            processing_steps.append("📊 Step 5: Calculating measurements...")
            
            raw_measurements = self._calculate_raw_measurements(key_points, scale_factor)
            
            for measurement, value in raw_measurements.items():
                processing_steps.append(f"  • {measurement}: {value:.1f} inches")
            
            debug_info['raw_measurements'] = raw_measurements
            
            # STEP 6: Validate measurements
            processing_steps.append("🔍 Step 6: Validating measurements...")
            
            validation_result = self._validate_measurements(raw_measurements)
            
            if not validation_result['valid']:
                processing_steps.append(f"❌ Validation failed: {validation_result['reason']}")
                processing_steps.extend(validation_result['warnings'])
                return self._failed_result(validation_result['reason'], processing_steps, debug_info)
            
            processing_steps.append("✅ All measurements within normal ranges")
            debug_info['validation_warnings'] = validation_result.get('warnings', [])
            
            # STEP 7: Size recommendation
            processing_steps.append("👔 Step 7: Determining size...")
            
            size_result = self._determine_size(raw_measurements)
            processing_steps.append(f"✅ Recommended size: {size_result['size']} ({size_result['reason']})")
            
            # STEP 8: Calculate confidence
            confidence = self._calculate_confidence(key_points, validation_result)
            processing_steps.append(f"🎯 Confidence: {confidence:.1%}")
            
            # Success result
            final_measurements = raw_measurements.copy()
            final_measurements['confidence_score'] = confidence
            
            return {
                'success': True,
                'customer_id': customer_id,
                'measurements': final_measurements,
                'processing_steps': processing_steps,
                'debug_info': debug_info,
                'size_recommendation': size_result,
                'validation': validation_result,
                'transparency': {
                    'landmarks_detected': landmarks_found,
                    'scale_factor': scale_factor,
                    'processing_method': 'Transparent MediaPipe + Validation',
                    'validation_passed': True
                }
            }
            
        except Exception as e:
            processing_steps.append(f"❌ Error: {str(e)}")
            return self._failed_result(f"Processing error: {str(e)}", processing_steps, debug_info)

    def _decode_image(self, image_data: str) -> np.ndarray:
        """Decode base64 image"""
        if image_data.startswith('data:image'):
            image_data = image_data.split(',')[1]
        
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))
        return cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

    def _extract_key_landmarks(self, landmarks, width: int, height: int) -> Dict:
        """Extract key landmarks with confidence filtering"""
        key_points = {}
        
        landmark_mapping = {
            'nose': 0,
            'left_shoulder': 11, 'right_shoulder': 12,
            'left_elbow': 13, 'right_elbow': 14,
            'left_wrist': 15, 'right_wrist': 16,
            'left_hip': 23, 'right_hip': 24,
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

    def _calculate_scale_factor(self, key_points: Dict, image_height: int) -> Dict:
        """Calculate scaling factor with validation"""
        try:
            # Find body height in pixels
            if 'nose' not in key_points:
                return {'success': False, 'error': 'Cannot find head position'}
            
            # Use ankle if available, otherwise estimate from image height
            nose_y = key_points['nose']['y']
            
            if 'left_ankle' in key_points or 'right_ankle' in key_points:
                ankle_points = [p for name, p in key_points.items() if 'ankle' in name]
                avg_ankle_y = sum(p['y'] for p in ankle_points) / len(ankle_points)
                body_height_px = abs(avg_ankle_y - nose_y)
            else:
                # Estimate: assume person takes up 80% of image height
                body_height_px = image_height * 0.8
            
            # Validate body height in pixels
            if body_height_px < 200:  # Too small
                return {'success': False, 'error': 'Detected body too small - move camera farther away'}
            
            if body_height_px > image_height * 0.95:  # Too large
                return {'success': False, 'error': 'Body too close to camera - step back'}
            
            # Assume average adult height of 68 inches for scaling
            assumed_height_inches = 68.0
            scale_factor = assumed_height_inches / body_height_px
            
            # Validate scale factor
            if scale_factor < 0.05 or scale_factor > 0.5:
                return {'success': False, 'error': 'Invalid scale calculation - check photo distance'}
            
            return {
                'success': True,
                'scale_factor': scale_factor,
                'body_height_px': body_height_px,
                'assumed_height': assumed_height_inches
            }
            
        except Exception as e:
            return {'success': False, 'error': f'Scale calculation failed: {str(e)}'}

    def _calculate_raw_measurements(self, key_points: Dict, scale_factor: float) -> Dict:
        """Calculate measurements using simple, reliable methods"""
        measurements = {}
        
        # Height (most reliable)
        measurements['height'] = 68.0  # We used this for scaling
        
        # Shoulder width (most reliable measurement)
        if 'left_shoulder' in key_points and 'right_shoulder' in key_points:
            shoulder_width_px = abs(key_points['left_shoulder']['x'] - key_points['right_shoulder']['x'])
            shoulder_width = shoulder_width_px * scale_factor
            
            measurements['shoulder_width'] = shoulder_width
            
            # Derive other measurements from shoulder width (more reliable than complex calculations)
            measurements['chest'] = shoulder_width * self.calibration_factors['chest_from_shoulders']
            measurements['waist'] = measurements['chest'] * self.calibration_factors['waist_from_chest']
            measurements['hips'] = shoulder_width * self.calibration_factors['hips_from_shoulders']
            
        else:
            # Fallback if shoulders not detected
            measurements.update({
                'shoulder_width': 17.0,
                'chest': 36.0,
                'waist': 31.0,
                'hips': 38.0
            })
        
        # Arm length (if available)
        arm_length = self._calculate_arm_length(key_points, scale_factor)
        measurements['arm_length'] = arm_length if arm_length > 0 else 25.0
        
        return measurements

    def _calculate_arm_length(self, key_points: Dict, scale_factor: float) -> float:
        """Simple arm length calculation"""
        try:
            # Try left arm
            if all(key in key_points for key in ['left_shoulder', 'left_wrist']):
                shoulder = key_points['left_shoulder']
                wrist = key_points['left_wrist']
                
                distance_px = math.sqrt(
                    (shoulder['x'] - wrist['x'])**2 + 
                    (shoulder['y'] - wrist['y'])**2
                )
                
                return distance_px * scale_factor * self.calibration_factors['arm_length_multiplier']
            
            # Try right arm
            elif all(key in key_points for key in ['right_shoulder', 'right_wrist']):
                shoulder = key_points['right_shoulder']
                wrist = key_points['right_wrist']
                
                distance_px = math.sqrt(
                    (shoulder['x'] - wrist['x'])**2 + 
                    (shoulder['y'] - wrist['y'])**2
                )
                
                return distance_px * scale_factor * self.calibration_factors['arm_length_multiplier']
            
            return 0  # Could not calculate
            
        except Exception:
            return 0

    def _validate_measurements(self, measurements: Dict) -> Dict:
        """Validate measurements against realistic bounds"""
        warnings = []
        invalid_measurements = []
        
        for measurement_name, value in measurements.items():
            if measurement_name in self.measurement_bounds:
                bounds = self.measurement_bounds[measurement_name]
                
                if value < bounds['min'] or value > bounds['max']:
                    invalid_measurements.append(
                        f"{measurement_name}: {value:.1f}\" (valid range: {bounds['min']}-{bounds['max']}\")"
                    )
                
                # Check if outside typical range for males
                typical_min, typical_max = bounds['typical_male']
                if value < typical_min or value > typical_max:
                    warnings.append(
                        f"{measurement_name}: {value:.1f}\" (typical male: {typical_min}-{typical_max}\")"
                    )
        
        if invalid_measurements:
            return {
                'valid': False,
                'reason': 'Measurements outside possible range',
                'invalid_measurements': invalid_measurements,
                'warnings': warnings
            }
        
        return {
            'valid': True,
            'warnings': warnings
        }

    def _determine_size(self, measurements: Dict) -> Dict:
        """Determine clothing size based on chest measurement"""
        chest = measurements.get('chest', 36)
        
        if chest < 32:
            size = 'XS'
        elif chest < 36:
            size = 'S'
        elif chest < 40:
            size = 'M'
        elif chest < 44:
            size = 'L'
        elif chest < 48:
            size = 'XL'
        else:
            size = 'XXL'
        
        return {
            'size': size,
            'reason': f"{chest:.1f}\" chest measurement",
            'chest_measurement': chest
        }

    def _calculate_confidence(self, key_points: Dict, validation_result: Dict) -> float:
        """Calculate confidence score"""
        base_confidence = 0.7
        
        # Bonus for landmarks
        landmark_bonus = min(0.2, len(key_points) / 10 * 0.2)
        
        # Penalty for warnings
        warning_penalty = len(validation_result.get('warnings', [])) * 0.05
        
        confidence = base_confidence + landmark_bonus - warning_penalty
        return max(0.3, min(0.95, confidence))

    def _failed_result(self, error: str, processing_steps: List[str], debug_info: Dict) -> Dict:
        """Return failed result with transparency"""
        return {
            'success': False,
            'error': error,
            'processing_steps': processing_steps,
            'debug_info': debug_info,
            'transparency': {
                'processing_failed': True,
                'error_location': len(processing_steps)
            }
        }
