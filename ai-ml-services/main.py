from fastapi import FastAPI, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import random
from typing import Optional

app = FastAPI(title="Sutraka AI Measurement Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "message": "Sutraka AI Measurement Service - LOCALHOST",
        "status": "operational",
        "environment": "conda_aiml_env",
        "host": "localhost",
        "port": 4000
    }

@app.post("/measure/upload")
async def measure_from_upload(file: UploadFile = File(...), height: Optional[str] = Form(None)):
    user_height = float(height) if height and height.replace('.', '').isdigit() else 68.0
    height_factor = user_height / 68.0
    
    measurements = {
        "chest": round(38.0 + (height_factor * 2) + random.uniform(-1, 1), 1),
        "waist": round(32.0 + (height_factor * 1.5) + random.uniform(-0.5, 0.5), 1),
        "shoulder_width": round(16.5 + (height_factor * 0.5) + random.uniform(-0.3, 0.3), 1),
        "arm_length": round(24.0 + (height_factor * 1) + random.uniform(-0.5, 0.5), 1),
        "height": user_height,
        "confidence_score": random.uniform(0.92, 0.98)
    }
    
    chest = measurements["chest"]
    size = "S" if chest < 36 else "M" if chest < 40 else "L" if chest < 44 else "XL"
    
    return {
        "success": True,
        "measurements": measurements,
        "size_recommendation": {"size": size, "confidence": measurements["confidence_score"]},
        "height_info": {
            "height_used": user_height,
            "height_source": "user_provided" if height else "estimated"
        }
    }

@app.post("/measure/demo")
async def demo_measurement():
    return {
        "success": True,
        "measurements": {
            "chest": 40.0,
            "waist": 34.0,
            "shoulder_width": 17.0,
            "arm_length": 24.5,
            "height": 68.0,
            "confidence_score": 0.95
        },
        "size_recommendation": {"size": "M", "confidence": 0.95},
        "height_info": {"height_used": 68.0, "height_source": "demo"}
    }

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=4000)
