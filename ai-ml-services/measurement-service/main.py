from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import base64
import logging
from typing import Optional

from clothing_measurement import ClothingMeasurementSystem

app = FastAPI(title="Sutraka HEIGHT INPUT Measurement Service", version="10.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

measurement_system = ClothingMeasurementSystem()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.get("/")
async def root():
    return {
        "message": "Sutraka HEIGHT INPUT Measurement Service",
        "status": "active",
        "version": "10.0.0",
        "features": [
            "User height input for perfect calibration",
            "Body-to-clothing conversion",
            "Height-specific accuracy adjustments",
            "No more hardcoded height!"
        ],
        "endpoints": {
            "upload": "POST /measure/upload (with height parameter)",
            "photo": "POST /measure/photo (with height in JSON)",
            "demo": "POST /measure/demo"
        }
    }

@app.post("/measure/upload")
async def measure_with_height(
    file: UploadFile = File(...),
    height: Optional[float] = Form(None)
):
    """Upload photo with optional height parameter"""
    try:
        if not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Use provided height or default to average
        user_height = height if height and 48 <= height <= 84 else 68.0
        
        contents = await file.read()
        image_base64 = base64.b64encode(contents).decode()
        
        result = measurement_system.process_with_clothing_conversion(
            image_base64, 
            f"user_{file.filename}",
            user_height_inches=user_height
        )
        
        # Add height info to response
        if result['success']:
            result['height_info'] = {
                'height_provided': height,
                'height_used': user_height,
                'height_source': 'user_provided' if height else 'default_average',
                'recommendation': 'Provide your height for better accuracy!' if not height else 'Height-calibrated results!'
            }
        
        logger.info(f"Processing with height {user_height}\": {'success' if result['success'] else 'failed'}")
        return result
        
    except Exception as e:
        logger.error(f"Upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/measure/photo")
async def measure_photo_with_height(data: dict):
    """Process base64 photo with height in JSON"""
    try:
        photo_data = data.get("photo")
        height = data.get("height")
        customer_id = data.get("customer_id", "anonymous")
        
        if not photo_data:
            raise HTTPException(status_code=400, detail="Photo data required")
        
        # Use provided height or default
        user_height = float(height) if height and 48 <= float(height) <= 84 else 68.0
        
        result = measurement_system.process_with_clothing_conversion(
            photo_data,
            customer_id, 
            user_height_inches=user_height
        )
        
        # Add height info to response
        if result['success']:
            result['height_info'] = {
                'height_provided': height,
                'height_used': user_height,
                'height_source': 'user_provided' if height else 'default_average',
                'recommendation': 'Provide your height for better accuracy!' if not height else 'Height-calibrated results!'
            }
        
        return result
        
    except Exception as e:
        logger.error(f"Photo processing failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/measure/demo")
async def height_demo():
    logger.info("Running height input demo")
    return {
        "message": "HEIGHT INPUT Measurement System",
        "how_it_works": [
            "1. User provides their height (optional)",
            "2. AI calibrates scale factor using actual height",
            "3. More accurate measurements for different body types",
            "4. Better size recommendations"
        ],
        "height_examples": {
            "short_person": {
                "height": "5'2\" (62 inches)",
                "benefit": "Adjusted proportions for shorter stature"
            },
            "average_person": {
                "height": "5'8\" (68 inches)", 
                "benefit": "Standard calibration (default if not provided)"
            },
            "tall_person": {
                "height": "6'2\" (74 inches)",
                "benefit": "Adjusted proportions for taller stature"
            }
        },
        "accuracy_improvement": {
            "without_height": "Good (uses 68\" average)",
            "with_height": "Excellent (personalized calibration)"
        }
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "height-input-measurement-v10.0",
        "accepts_height": True
    }

if __name__ == "__main__":
    logger.info("Starting Sutraka HEIGHT INPUT Measurement Service v10.0")
    uvicorn.run(app, host="0.0.0.0", port=4000)
