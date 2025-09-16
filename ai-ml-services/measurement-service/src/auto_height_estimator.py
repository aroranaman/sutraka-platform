#!/usr/bin/env python3
"""
Sutraka Auto-Height Estimation
Estimate person's height from body proportions without manual input
"""

import mediapipe as mp
import numpy as np
from typing import Dict, Optional

class AutoHeightEstimator:
    def __init__(self):
        """Initialize with standard human proportion ratios"""
        self.mp_pose = mp.solutions.pose
        
        # Standard human body proportions (Leonardo da Vinci + modern anthropometry)
        self.body_proportions = {
            'head_to_total_height': 1/8,  # Head is ~1/8 of total height
            'shoulder_to_hip_ratio': 0.3,  # Shoulder-hip distance is ~30% of height
            'arm_span_to_height': 1.0,    # Arm span ≈ height
            'leg_to_total_ratio': 0.5,    # Legs are ~50% of total height
        }
        
        # Gender and ethnicity adjustments
        self.ethnicity_adjustments = {
            'indian': {
                'male': {'torso_ratio': 1.02, 'leg_ratio': 0.98},
                'female': {'torso_ratio': 1.01, 'leg_ratio': 0.99}
            },
            'default': {
                'male': {'torso_ratio': 1.0, 'leg_ratio': 1.0},
                'female': {'torso_ratio': 1.0, 'leg_ratio': 1.0}
            }
        }
    
    def estimate_height_from_landmarks(self, landmarks, image_shape: tuple, 
                                     gender: str = 'female', 
                                     ethnicity: str = 'indian') -> Dict:
        """
        Estimate height using multiple body proportion methods
        """
        h, w = image_shape[:2]
        pose_landmarks = landmarks.landmark
        
        height_estimates = []
        confidence_scores = []
        methods_used = []
        
        # Method 1: Head-to-body ratio
        head_height_estimate = self._estimate_from_head_ratio(pose_landmarks, h, w)
        if head_height_estimate:
            height_estimates.append(head_height_estimate['height'])
            confidence_scores.append(head_height_estimate['confidence'])
            methods_used.append('head_ratio')
        
        # Method 2: Shoulder-to-hip distance
        torso_height_estimate = self._estimate_from_torso_ratio(pose_landmarks, h, w)
        if torso_height_estimate:
            height_estimates.append(torso_height_estimate['height'])
            confidence_scores.append(torso_height_estimate['confidence'])
            methods_used.append('torso_ratio')
        
        # Method 3: Full body span (if visible)
        full_body_estimate = self._estimate_from_full_body(pose_landmarks, h, w)
        if full_body_estimate:
            height_estimates.append(full_body_estimate['height'])
            confidence_scores.append(full_body_estimate['confidence'])
            methods_used.append('full_body')
        
        # Method 4: Arm span (if arms are visible)
        arm_span_estimate = self._estimate_from_arm_span(pose_landmarks, h, w)
        if arm_span_estimate:
            height_estimates.append(arm_span_estimate['height'])
            confidence_scores.append(arm_span_estimate['confidence'])
            methods_used.append('arm_span')
        
        if not height_estimates:
            return {
                'estimated_height': 165,  # Default fallback
                'confidence': 30,
                'method': 'fallback_default',
                'note': 'Could not reliably estimate height, using average'
            }
        
        # Apply ethnicity/gender adjustments
        adjustments = self.ethnicity_adjustments.get(ethnicity, self.ethnicity_adjustments['default'])
        gender_adj = adjustments.get(gender, adjustments['female'])
        
        # Weighted average of estimates
        weights = np.array(confidence_scores)
        weighted_height = np.average(height_estimates, weights=weights)
        
        # Apply gender/ethnicity adjustment
        adjusted_height = weighted_height * gender_adj.get('torso_ratio', 1.0)
        
        return {
            'estimated_height': round(adjusted_height, 1),
            'confidence': round(np.mean(confidence_scores), 1),
            'methods_used': methods_used,
            'raw_estimates': height_estimates,
            'adjustment_applied': f"{ethnicity}_{gender}"
        }
    
    def _estimate_from_head_ratio(self, landmarks, h: int, w: int) -> Optional[Dict]:
        """Estimate height using head-to-body proportion"""
        try:
            # Get head landmarks
            nose = landmarks[self.mp_pose.PoseLandmark.NOSE]
            left_ear = landmarks[self.mp_pose.PoseLandmark.LEFT_EAR]
            right_ear = landmarks[self.mp_pose.PoseLandmark.RIGHT_EAR]
            
            # Calculate head height (approximate)
            head_top_y = min(left_ear.y, right_ear.y) - 0.02  # Slightly above ears
            head_bottom_y = nose.y + 0.03  # Slightly below nose
            head_height_px = abs(head_bottom_y - head_top_y) * h
            
            # Estimate total height (head is ~1/8 of height)
            estimated_height_cm = (head_height_px / h) * 8 * 170  # Scale to reasonable height
            
            # Confidence based on landmark visibility
            confidence = min(100, (nose.visibility + left_ear.visibility + right_ear.visibility) / 3 * 100)
            
            return {
                'height': max(150, min(200, estimated_height_cm)),  # Clamp to realistic range
                'confidence': confidence
            }
        except:
            return None
    
    def _estimate_from_torso_ratio(self, landmarks, h: int, w: int) -> Optional[Dict]:
        """Estimate height using shoulder-to-hip proportion"""
        try:
            # Shoulder and hip landmarks
            left_shoulder = landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER]
            right_shoulder = landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER]
            left_hip = landmarks[self.mp_pose.PoseLandmark.LEFT_HIP]
            right_hip = landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP]
            
            # Calculate torso height
            shoulder_y = (left_shoulder.y + right_shoulder.y) / 2
            hip_y = (left_hip.y + right_hip.y) / 2
            torso_height_px = abs(shoulder_y - hip_y) * h
            
            # Torso is approximately 30% of total height
            estimated_height_cm = (torso_height_px / h) * (1/0.3) * 170
            
            # Confidence based on all landmark visibility
            landmarks_visibility = [left_shoulder.visibility, right_shoulder.visibility, 
                                  left_hip.visibility, right_hip.visibility]
            confidence = np.mean(landmarks_visibility) * 100
            
            return {
                'height': max(150, min(200, estimated_height_cm)),
                'confidence': confidence
            }
        except:
            return None
    
    def _estimate_from_full_body(self, landmarks, h: int, w: int) -> Optional[Dict]:
        """Estimate height from full body span (head to toe)"""
        try:
            # Find highest and lowest points
            nose = landmarks[self.mp_pose.PoseLandmark.NOSE]
            left_ankle = landmarks[self.mp_pose.PoseLandmark.LEFT_ANKLE]
            right_ankle = landmarks[self.mp_pose.PoseLandmark.RIGHT_ANKLE]
            
            # Calculate full body height in pixels
            head_y = nose.y
            foot_y = max(left_ankle.y, right_ankle.y)
            body_height_px = abs(foot_y - head_y) * h
            
            # Estimate real height (assume person takes up ~80% of image height)
            image_fill_ratio = body_height_px / h
            estimated_height_cm = 170 * (image_fill_ratio / 0.8)
            
            # Confidence based on landmark visibility
            confidence = min(100, (nose.visibility + left_ankle.visibility + right_ankle.visibility) / 3 * 100)
            
            return {
                'height': max(150, min(200, estimated_height_cm)),
                'confidence': confidence
            }
        except:
            return None
    
    def _estimate_from_arm_span(self, landmarks, h: int, w: int) -> Optional[Dict]:
        """Estimate height from arm span (arm span ≈ height)"""
        try:
            left_wrist = landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST]
            right_wrist = landmarks[self.mp_pose.PoseLandmark.RIGHT_WRIST]
            
            # Calculate arm span
            arm_span_px = abs(left_wrist.x - right_wrist.x) * w
            
            # Estimate height from arm span (typically arm span ≈ height)
            # Scale based on image proportions
            estimated_height_cm = (arm_span_px / w) * 200  # Rough scaling
            
            # Lower confidence since arm position varies
            confidence = min(80, (left_wrist.visibility + right_wrist.visibility) / 2 * 100 * 0.7)
            
            return {
                'height': max(150, min(200, estimated_height_cm)),
                'confidence': confidence
            }
        except:
            return None

def main():
    """Test the height estimator"""
    print("🔬 Testing Auto-Height Estimation")
    print("This would normally process a real photo with MediaPipe landmarks")

if __name__ == "__main__":
    main()
