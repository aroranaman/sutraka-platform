import cv2
import mediapipe as mp
import numpy as np
from advanced_measurement_engine import AdvancedBodyMeasurement
import base64

# Test with a real photo
def test_real_measurement():
    measurement_engine = AdvancedBodyMeasurement()
    
    print("🧪 Testing real photo processing...")
    
    # You can test with any image file
    # For now, let's create a simple test
    print("📸 Ready to process real photos")
    print("📁 Place a photo in this folder and update the path below")
    
    # Uncomment and update path when you have a test photo
    # image_path = "test_photo.jpg"
    # image = cv2.imread(image_path)
    # if image is not None:
    #     # Convert to base64 for API
    #     _, buffer = cv2.imencode('.jpg', image)
    #     image_base64 = base64.b64encode(buffer).decode()
    #     
    #     # Process with MediaPipe
    #     cv_image, results = measurement_engine.process_image(image_base64)
    #     key_points = measurement_engine.extract_key_points(results)
    #     measurements = measurement_engine.calculate_measurements(key_points)
    #     
    #     print("✅ Real measurements:", measurements)
    # else:
    #     print("❌ No test photo found")

if __name__ == "__main__":
    test_real_measurement()
