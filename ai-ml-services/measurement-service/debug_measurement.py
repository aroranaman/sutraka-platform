import cv2
import mediapipe as mp
import numpy as np
from typing import Dict, List, Tuple, Optional
import base64
from PIL import Image
import io
import math
import logging

class DebugMeasurementSystem:
    """
    Measurement system with full debug visibility and correction capability
    """
    
    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=True,
            model_complexity=2,
            enable_segmentation=True,
            min_detection_confidence=0.7
        )
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)

    def process_with_debug(self, image_data: str, customer_id: str, user_height_inches: float = None) -> Dict:
        """Process with extensive debug information"""
        processing_steps = []
        debug_info = {}
        
        try:
            # STEP 1: Image processing
            processing_steps.append("📸 Step 1: Processing image...")
            
            cv_image = self._decode_image(image_data)
            height, width = cv_image.shape[:2]
            
            processing_steps.append(f"✅ Image: {width}x{height} pixels")
            debug_info['image_width'] = width
            debug_info['image_height'] = height
            debug_info['total_pixels'] = width * height
            
            # STEP 2: MediaPipe processing
            processing_steps.append("🤖 Step 2: Detecting pose...")
            
            rgb_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
            results = self.pose.process(rgb_image)
            
            if not results.pose_landmarks:
                return self._failed_result("No person detected", processing_steps, debug_info)
            
            processing_steps.append("✅ Pose detected successfully")
            
            # STEP 3: Extract landmarks with pixel coordinates
            processing_steps.append("📐 Step 3: Extracting landmarks...")
            
            landmarks = results.pose_landmarks.landmark
            key_points = self._extract_landmarks_with_debug(landmarks, width, height)
            
            processing_steps.append(f"✅ Found {len(key_points)} landmarks")
            debug_info['landmarks'] = {name: f"({p['x']:.0f}, {p['y']:.0f})" for name, p in key_points.items()}
            
            # STEP 4: DETAILED SCALE CALCULATION DEBUG
            processing_steps.append("🔍 Step 4: Scale calculation (DEBUG MODE)...")
            
            scale_debug = self._debug_scale_calculation(key_points, width, height, user_height_inches)
            
            for step in scale_debug['steps']:
                processing_steps.append(f"  {step}")
            
            debug_info.update(scale_debug['debug_data'])
            
            # STEP 5: PIXEL MEASUREMENTS DEBUG
            processing_steps.append("📏 Step 5: Pixel measurements (DEBUG)...")
            
            pixel_measurements = self._calculate_pixel_measurements(key_points)
            
            for measurement, pixels in pixel_measurements.items():
                processing_steps.append(f"  • {measurement}: {pixels:.0f} pixels")
            
            debug_info['pixel_measurements'] = pixel_measurements
            
            # STEP 6: CONVERSION TO INCHES DEBUG
            processing_steps.append("📐 Step 6: Converting to inches (DEBUG)...")
            
            scale_factor = scale_debug['scale_factor']
            inch_measurements = {}
            
            for measurement, pixels in pixel_measurements.items():
                inches = pixels * scale_factor
                inch_measurements[measurement] = inches
                processing_steps.append(f"  • {measurement}: {pixels:.0f}px × {scale_factor:.4f} = {inches:.1f}\"")
            
            debug_info['inch_measurements_raw'] = inch_measurements
            
            # STEP 7: SCALE CORRECTION SYSTEM
            processing_steps.append("🔧 Step 7: Scale correction analysis...")
            
            # Known reference: average adult male shoulder width is ~18 inches
            if 'shoulder_width' in inch_measurements:
                measured_shoulder = inch_measurements['shoulder_width']
                expected_shoulder = 18.0  # Average adult male
                correction_factor = expected_shoulder / measured_shoulder
                
                processing_steps.append(f"  • Measured shoulder: {measured_shoulder:.1f}\"")
                processing_steps.append(f"  • Expected shoulder: {expected_shoulder:.1f}\"")
                processing_steps.append(f"  • Correction factor: {correction_factor:.2f}x")
                
                # Apply correction
                corrected_measurements = {}
                for measurement, value in inch_measurements.items():
                    corrected = value * correction_factor
                    corrected_measurements[measurement] = corrected
                    processing_steps.append(f"  • Corrected {measurement}: {value:.1f}\" → {corrected:.1f}\"")
                
                debug_info['correction_factor'] = correction_factor
                debug_info['corrected_measurements'] = corrected_measurements
                
                # Use corrected measurements
                final_measurements = corrected_measurements
                
            else:
                processing_steps.append("  ⚠️ No shoulder landmarks - using raw measurements")
                final_measurements = inch_measurements
                debug_info['correction_factor'] = 1.0
            
            # STEP 8: Add height
            final_measurements['height'] = user_height_inches or 68.0
            final_measurements['confidence_score'] = self._calculate_debug_confidence(key_points, scale_debug)
            
            # STEP 9: Size recommendation
            processing_steps.append("👔 Step 8: Size recommendation...")
            
            chest = final_measurements.get('chest', 36)
            if chest < 32:
                size = 'XS'
            elif chest < 36:
                size = 'S' 
            elif chest < 40:
                size = 'M'
            elif chest < 44:
                size = 'L'
            else:
                size = 'XL'
            
            processing_steps.append(f"✅ Size: {size} (based on {chest:.1f}\" chest)")
            
            return {
                'success': True,
                'customer_id': customer_id,
                'measurements': final_measurements,
                'processing_steps': processing_steps,
                'debug_info': debug_info,
                'size_recommendation': {
                    'size': size,
                    'reason': f"{chest:.1f}\" chest measurement",
                    'chest_measurement': chest
                },
                'scale_analysis': {
                    'scale_factor_used': scale_factor,
                    'correction_applied': debug_info.get('correction_factor', 1.0),
                    'method': scale_debug.get('method', 'unknown')
                }
            }
            
        except Exception as e:
            processing_steps.append(f"❌ Error: {str(e)}")
            return self._failed_result(str(e), processing_steps, debug_info)

    def _debug_scale_calculation(self, key_points: Dict, width: int, height: int, user_height: float = None) -> Dict:
        """Debug scale calculation with detailed steps"""
        steps = []
        debug_data = {}
        
        # METHOD 1: User provided height (most accurate)
        if user_height:
            steps.append(f"🎯 Using user-provided height: {user_height}\"")
            
            # Find body height in pixels
            if 'nose' in key_points and ('left_ankle' in key_points or 'right_ankle' in key_points):
                nose_y = key_points['nose']['y']
                ankle_points = [p for name, p in key_points.items() if 'ankle' in name]
                avg_ankle_y = sum(p['y'] for p in ankle_points) / len(ankle_points)
                body_height_px = abs(avg_ankle_y - nose_y)
                
                scale_factor = user_height / body_height_px
                
                steps.append(f"📏 Nose position: {nose_y:.0f}px")
                steps.append(f"📏 Ankle position: {avg_ankle_y:.0f}px") 
                steps.append(f"📏 Body height: {body_height_px:.0f}px")
                steps.append(f"🔢 Scale: {user_height}\" ÷ {body_height_px:.0f}px = {scale_factor:.4f}")
                
                debug_data.update({
                    'method': 'User Height + Ankle Detection',
                    'body_height_pixels': body_height_px,
                    'scale_factor': scale_factor,
                    'user_height_provided': user_height
                })
                
                return {'steps': steps, 'debug_data': debug_data, 'scale_factor': scale_factor}
        
        # METHOD 2: Ankle detection with assumed height
        if 'nose' in key_points and ('left_ankle' in key_points or 'right_ankle' in key_points):
            nose_y = key_points['nose']['y']
            ankle_points = [p for name, p in key_points.items() if 'ankle' in name]
            avg_ankle_y = sum(p['y'] for p in ankle_points) / len(ankle_points)
            body_height_px = abs(avg_ankle_y - nose_y)
            
            assumed_height = 68.0  # Average adult male height
            scale_factor = assumed_height / body_height_px
            
            steps.append(f"📏 Nose position: {nose_y:.0f}px")
            steps.append(f"📏 Ankle position: {avg_ankle_y:.0f}px")
            steps.append(f"📏 Body height: {body_height_px:.0f}px")
            steps.append(f"🔢 Assumed height: {assumed_height}\"")
            steps.append(f"🔢 Scale: {assumed_height}\" ÷ {body_height_px:.0f}px = {scale_factor:.4f}")
            
            debug_data.update({
                'method': 'Ankle Detection + Assumed Height',
                'body_height_pixels': body_height_px,
                'scale_factor': scale_factor,
                'assumed_height': assumed_height
            })
            
            return {'steps': steps, 'debug_data': debug_data, 'scale_factor': scale_factor}
        
        # METHOD 3: Hip estimation
        if 'nose' in key_points and ('left_hip' in key_points or 'right_hip' in key_points):
            nose_y = key_points['nose']['y']
            hip_points = [p for name, p in key_points.items() if 'hip' in name]
            avg_hip_y = sum(p['y'] for p in hip_points) / len(hip_points)
            hip_to_head_px = abs(avg_hip_y - nose_y)
            
            # Hip to head is roughly 40% of total height
            body_height_px = hip_to_head_px / 0.4
            assumed_height = 68.0
            scale_factor = assumed_height / body_height_px
            
            steps.append(f"📏 Nose position: {nose_y:.0f}px")
            steps.append(f"�� Hip position: {avg_hip_y:.0f}px")
            steps.append(f"📏 Hip-to-head: {hip_to_head_px:.0f}px")
            steps.append(f"📏 Estimated body height: {body_height_px:.0f}px (hip-to-head ÷ 0.4)")
            steps.append(f"🔢 Scale: {assumed_height}\" ÷ {body_height_px:.0f}px = {scale_factor:.4f}")
            
            debug_data.update({
                'method': 'Hip Estimation',
                'body_height_pixels': body_height_px,
                'scale_factor': scale_factor,
                'hip_to_head_pixels': hip_to_head_px
            })
            
            return {'steps': steps, 'debug_data': debug_data, 'scale_factor': scale_factor}
        
        # METHOD 4: Fallback
        steps.append("⚠️ Using fallback scale calculation")
        body_height_px = height * 0.7  # Assume 70% of image
        scale_factor = 68.0 / body_height_px
        
        steps.append(f"📏 Estimated body height: {body_height_px:.0f}px (70% of image)")
        steps.append(f"🔢 Scale: 68\" ÷ {body_height_px:.0f}px = {scale_factor:.4f}")
        
        debug_data.update({
            'method': 'Fallback Estimation',
            'body_height_pixels': body_height_px,
            'scale_factor': scale_factor
        })
        
        return {'steps': steps, 'debug_data': debug_data, 'scale_factor': scale_factor}

    def _calculate_pixel_measurements(self, key_points: Dict) -> Dict:
        """Calculate measurements in pixels"""
        measurements = {}
        
        # Shoulder width
        if 'left_shoulder' in key_points and 'right_shoulder' in key_points:
            measurements['shoulder_width'] = abs(
                key_points['left_shoulder']['x'] - key_points['right_shoulder']['x']
            )
        
        # Hip width
        if 'left_hip' in key_points and 'right_hip' in key_points:
            measurements['hip_width'] = abs(
                key_points['left_hip']['x'] - key_points['right_hip']['x']
            )
        
        # Torso height (shoulder to hip)
        if ('left_shoulder' in key_points or 'right_shoulder' in key_points) and \
           ('left_hip' in key_points or 'right_hip' in key_points):
            
            shoulder_y = key_points.get('left_shoulder', key_points.get('right_shoulder', {})).get('y', 0)
            hip_y = key_points.get('left_hip', key_points.get('right_hip', {})).get('y', 0)
            
            measurements['torso_height'] = abs(shoulder_y - hip_y)
        
        # Estimate chest and waist from shoulder width
        if 'shoulder_width' in measurements:
            measurements['chest'] = measurements['shoulder_width'] * 1.4  # Chest ~1.4x shoulder
            measurements['waist'] = measurements['shoulder_width'] * 1.2  # Waist ~1.2x shoulder
            measurements['hips'] = measurements.get('hip_width', measurements['shoulder_width'] * 1.1)
        
        return measurements

    def _decode_image(self, image_data: str) -> np.ndarray:
        """Decode base64 image"""
        if image_data.startswith('data:image'):
            image_data = image_data.split(',')[1]
        
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))
        return cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

    def _extract_landmarks_with_debug(self, landmarks, width: int, height: int) -> Dict:
        """Extract landmarks with debug info"""
        key_points = {}
        
        landmark_mapping = {
            'nose': 0,
            'left_shoulder': 11, 'right_shoulder': 12,
            'left_hip': 23, 'right_hip': 24,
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

    def _calculate_debug_confidence(self, key_points: Dict, scale_debug: Dict) -> float:
        """Calculate confidence with debug factors"""
        base_confidence = 0.6
        
        # Bonus for landmarks
        landmark_bonus = min(0.2, len(key_points) / 8 * 0.2)
        
        # Bonus for scale method
        method_bonus = {
            'User Height + Ankle Detection': 0.2,
            'Ankle Detection + Assumed Height': 0.15,
            'Hip Estimation': 0.05,
            'Fallback Estimation': 0.0
        }.get(scale_debug.get('debug_data', {}).get('method', ''), 0)
        
        confidence = base_confidence + landmark_bonus + method_bonus
        return max(0.3, min(0.9, confidence))

    def _failed_result(self, error: str, processing_steps: List[str], debug_info: Dict) -> Dict:
        """Return failed result with debug"""
        return {
            'success': False,
            'error': error,
            'processing_steps': processing_steps,
            'debug_info': debug_info
        }
