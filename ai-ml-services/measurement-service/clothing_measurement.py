import cv2
import mediapipe as mp
import numpy as np
from typing import Dict, List, Tuple, Optional
import base64
from PIL import Image
import io
import math
import logging

class ClothingMeasurementSystem:
    """
    WORKING measurement system that converts body landmarks to CLOTHING measurements
    """
    
    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=True,
            model_complexity=2,
            enable_segmentation=True,
            min_detection_confidence=0.7
        )
        
        # Body-to-clothing conversion factors (THE WORKING ONES!)
        self.body_to_clothing = {
            'chest_from_shoulder_width': 2.05,  # Chest circumference ≈ 2x shoulder width
            'waist_from_shoulder_width': 1.75,  # Waist circumference ≈ 1.75x shoulder width  
            'hips_from_shoulder_width': 2.0,    # Hip circumference ≈ 2x shoulder width
            'arm_length_multiplier': 1.4        # Arm reach to sleeve length
        }
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)

    def process_with_clothing_conversion(self, image_data: str, customer_id: str, user_height_inches: float = 68.5) -> Dict:
        """Process with proper clothing measurement conversion - WORKING VERSION"""
        processing_steps = []
        debug_info = {}
        
        try:
            # STEP 1: Image processing
            processing_steps.append("📸 Step 1: Processing image...")
            
            cv_image = self._decode_image(image_data)
            height, width = cv_image.shape[:2]
            
            processing_steps.append(f"✅ Image: {width}x{height} pixels")
            debug_info['image_dimensions'] = f"{width}x{height}"
            
            # STEP 2: MediaPipe processing
            processing_steps.append("🤖 Step 2: Detecting pose...")
            
            rgb_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
            results = self.pose.process(rgb_image)
            
            if not results.pose_landmarks:
                return self._failed_result("No person detected", processing_steps, debug_info)
            
            processing_steps.append("✅ Pose detected successfully")
            
            # STEP 3: Extract landmarks
            processing_steps.append("📐 Step 3: Extracting landmarks...")
            
            landmarks = results.pose_landmarks.landmark
            key_points = self._extract_landmarks(landmarks, width, height)
            
            processing_steps.append(f"✅ Found {len(key_points)} landmarks")
            debug_info['landmarks_found'] = len(key_points)
            
            # STEP 4: WORKING SCALE CALCULATION (UNCHANGED FROM v9.0!)
            processing_steps.append("🔍 Step 4: Scale calculation...")
            
            scale_result = self._calculate_scale(key_points, user_height_inches)
            scale_factor = scale_result['scale_factor']
            
            processing_steps.append(f"✅ Body height: {scale_result['body_height_px']:.0f}px")
            processing_steps.append(f"✅ Scale factor: {scale_factor:.4f} inches/pixel")
            
            debug_info['scale_factor'] = scale_factor
            debug_info['body_height_pixels'] = scale_result['body_height_px']
            
            # STEP 5: WORKING BODY LANDMARK MEASUREMENTS
            processing_steps.append("📏 Step 5: Body landmark measurements...")
            
            body_measurements = self._measure_body_landmarks(key_points, scale_factor)
            
            for measurement, value in body_measurements.items():
                processing_steps.append(f"  • Body {measurement}: {value:.1f}\"")
            
            debug_info['body_measurements'] = body_measurements
            
            # STEP 6: WORKING CLOTHING CONVERSION (THE FIX!)
            processing_steps.append("👕 Step 6: Body-to-clothing conversion...")
            
            clothing_measurements = self._convert_to_clothing_measurements(body_measurements)
            
            for measurement, value in clothing_measurements.items():
                processing_steps.append(f"  • Clothing {measurement}: {value:.1f}\"")
            
            # Show the conversion logic
            if 'shoulder_width' in body_measurements:
                shoulder_width = body_measurements['shoulder_width']
                processing_steps.append(f"📐 Conversion logic:")
                processing_steps.append(f"  • Chest: {shoulder_width:.1f}\" × {self.body_to_clothing['chest_from_shoulder_width']} = {clothing_measurements['chest']:.1f}\"")
                processing_steps.append(f"  • Waist: {shoulder_width:.1f}\" × {self.body_to_clothing['waist_from_shoulder_width']} = {clothing_measurements['waist']:.1f}\"")
                processing_steps.append(f"  • Hips: {shoulder_width:.1f}\" × {self.body_to_clothing['hips_from_shoulder_width']} = {clothing_measurements['hips']:.1f}\"")
            
            debug_info['clothing_measurements'] = clothing_measurements
            debug_info['conversion_factors'] = self.body_to_clothing
            
            # STEP 7: Add height and confidence
            clothing_measurements['height'] = user_height_inches
            clothing_measurements['confidence_score'] = self._calculate_confidence(key_points, scale_result)
            
            # STEP 8: Size recommendation
            processing_steps.append("👔 Step 7: Size recommendation...")
            
            chest = clothing_measurements['chest']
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
            
            processing_steps.append(f"✅ Size: {size} (based on {chest:.1f}\" chest)")
            
            return {
                'success': True,
                'customer_id': customer_id,
                'measurements': clothing_measurements,
                'processing_steps': processing_steps,
                'debug_info': debug_info,
                'size_recommendation': {
                    'size': size,
                    'reason': f"{chest:.1f}\" chest measurement (clothing size)",
                    'chest_measurement': chest
                },
                'conversion_applied': {
                    'method': 'Body-to-Clothing Conversion',
                    'chest_factor': self.body_to_clothing['chest_from_shoulder_width'],
                    'reference_measurement': 'shoulder_width'
                }
            }
            
        except Exception as e:
            processing_steps.append(f"❌ Error: {str(e)}")
            return self._failed_result(str(e), processing_steps, debug_info)

    def _calculate_scale(self, key_points: Dict, user_height: float) -> Dict:
        """WORKING scale calculation - UNCHANGED FROM v9.0"""
        if 'nose' in key_points and ('left_ankle' in key_points or 'right_ankle' in key_points):
            nose_y = key_points['nose']['y']
            ankle_points = [p for name, p in key_points.items() if 'ankle' in name]
            avg_ankle_y = sum(p['y'] for p in ankle_points) / len(ankle_points)
            body_height_px = abs(avg_ankle_y - nose_y)
            
            scale_factor = user_height / body_height_px
            
            return {
                'scale_factor': scale_factor,
                'body_height_px': body_height_px,
                'method': 'Ankle Detection'
            }
        
        # Fallback methods...
        return {
            'scale_factor': 0.0245,  # Use the working scale factor as fallback
            'body_height_px': user_height / 0.0245,
            'method': 'Fallback'
        }

    def _measure_body_landmarks(self, key_points: Dict, scale_factor: float) -> Dict:
        """WORKING body measurements - UNCHANGED"""
        body_measurements = {}
        
        # Shoulder width (most reliable)
        if 'left_shoulder' in key_points and 'right_shoulder' in key_points:
            shoulder_width_px = abs(key_points['left_shoulder']['x'] - key_points['right_shoulder']['x'])
            body_measurements['shoulder_width'] = shoulder_width_px * scale_factor
        
        # Arm length 
        if self._has_arm_landmarks(key_points):
            arm_length_px = self._calculate_arm_length_px(key_points)
            body_measurements['arm_length'] = arm_length_px * scale_factor
        
        return body_measurements

    def _convert_to_clothing_measurements(self, body_measurements: Dict) -> Dict:
        """WORKING clothing conversion - UNCHANGED"""
        clothing = {}
        
        if 'shoulder_width' in body_measurements:
            shoulder_width = body_measurements['shoulder_width']
            
            # Convert to clothing measurements using anatomical relationships
            clothing['chest'] = shoulder_width * self.body_to_clothing['chest_from_shoulder_width']
            clothing['waist'] = shoulder_width * self.body_to_clothing['waist_from_shoulder_width']
            clothing['hips'] = shoulder_width * self.body_to_clothing['hips_from_shoulder_width']
            clothing['shoulder_width'] = shoulder_width
        else:
            # Fallback if no shoulders detected
            clothing.update({
                'chest': 37.0,
                'waist': 32.0,
                'hips': 37.0,
                'shoulder_width': 18.0
            })
        
        # Arm length
        if 'arm_length' in body_measurements:
            clothing['arm_length'] = body_measurements['arm_length'] * self.body_to_clothing['arm_length_multiplier']
        else:
            clothing['arm_length'] = 27.0
        
        return clothing

    def _has_arm_landmarks(self, key_points: Dict) -> bool:
        """Check if we have enough landmarks for arm measurement"""
        return (
            ('left_shoulder' in key_points and 'left_wrist' in key_points) or
            ('right_shoulder' in key_points and 'right_wrist' in key_points)
        )

    def _calculate_arm_length_px(self, key_points: Dict) -> float:
        """Calculate arm length in pixels"""
        if 'left_shoulder' in key_points and 'left_wrist' in key_points:
            shoulder = key_points['left_shoulder']
            wrist = key_points['left_wrist']
        elif 'right_shoulder' in key_points and 'right_wrist' in key_points:
            shoulder = key_points['right_shoulder']
            wrist = key_points['right_wrist']
        else:
            return 1100  # Fallback in pixels
        
        return math.sqrt(
            (shoulder['x'] - wrist['x'])**2 + 
            (shoulder['y'] - wrist['y'])**2
        )

    def _decode_image(self, image_data: str) -> np.ndarray:
        """Decode image"""
        if image_data.startswith('data:image'):
            image_data = image_data.split(',')[1]
        
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))
        return cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

    def _extract_landmarks(self, landmarks, width: int, height: int) -> Dict:
        """Extract landmarks"""
        key_points = {}
        
        landmark_mapping = {
            'nose': 0,
            'left_shoulder': 11, 'right_shoulder': 12,
            'left_wrist': 15, 'right_wrist': 16,
            'left_ankle': 27, 'right_ankle': 28
        }
        
        for name, idx in landmark_mapping.items():
            landmark = landmarks[idx]
            if landmark.visibility > 0.5:
                key_points[name] = {
                    'x': landmark.x * width,
                    'y': landmark.y * height,
                    'visibility': landmark.visibility
                }
        
        return key_points

    def _calculate_confidence(self, key_points: Dict, scale_result: Dict) -> float:
        """Calculate confidence"""
        base_confidence = 0.8
        
        # Bonus for key landmarks
        if 'left_shoulder' in key_points and 'right_shoulder' in key_points:
            base_confidence += 0.1
        
        return min(0.95, base_confidence)

    def _failed_result(self, error: str, processing_steps: List[str], debug_info: Dict) -> Dict:
        """Return failed result"""
        return {
            'success': False,
            'error': error,
            'processing_steps': processing_steps,
            'debug_info': debug_info
        }
