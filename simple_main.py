from fastapi import FastAPI, HTTPException
import uvicorn
from typing import Dict
import random

app = FastAPI(title="Sutraka AI Measurement Service", version="1.0.0")

class SimpleBodyMeasurements:
    """Simplified measurement system for testing"""
    
    def generate_sample_measurements(self, customer_data: dict = None) -> Dict:
        """Generate realistic sample measurements"""
        # Base measurements with some randomization for testing
        base_chest = 36.0 + random.uniform(-4, 6)
        base_waist = 30.0 + random.uniform(-3, 5) 
        base_hips = 38.0 + random.uniform(-3, 5)
        
        measurements = {
            "chest": round(base_chest, 1),
            "waist": round(base_waist, 1),
            "hips": round(base_hips, 1),
            "shoulder_width": round(16.0 + random.uniform(-2, 4), 1),
            "arm_length": round(24.0 + random.uniform(-2, 4), 1),
            "height": round(66.0 + random.uniform(-6, 8), 1),
            "confidence_score": round(0.85 + random.uniform(-0.1, 0.1), 2)
        }
        
        return measurements

measurement_system = SimpleBodyMeasurements()

@app.get("/")
async def root():
    return {"message": "Sutraka AI Measurement Service", "status": "active", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "ai-measurement", "timestamp": "2025-09-21T11:08:00Z"}

@app.post("/measure/demo")
async def demo_measurement(customer_data: dict = {}):
    """
    Demo measurement endpoint - generates sample measurements
    """
    try:
        measurements = measurement_system.generate_sample_measurements(customer_data)
        
        return {
            "success": True,
            "measurements": measurements,
            "garment_sizes": {
                "recommended_size": "M" if 34 <= measurements["chest"] < 40 else "L",
                "size_chart": {
                    "xs": "chest < 32",
                    "s": "chest 32-36", 
                    "m": "chest 36-40",
                    "l": "chest 40-44",
                    "xl": "chest 44+"
                }
            },
            "fit_recommendations": {
                "chest_fit": "perfect" if measurements["confidence_score"] > 0.8 else "approximate",
                "recommended_size": "M" if 36 <= measurements["chest"] < 40 else ("S" if measurements["chest"] < 36 else "L"),
                "custom_adjustments": ["chest", "waist"] if measurements["confidence_score"] < 0.85 else [],
                "fabric_recommendations": {
                    "structured": measurements["chest"] > 38,
                    "flowing": measurements["waist"] < measurements["hips"] - 4,
                    "fitted": measurements["confidence_score"] > 0.9
                }
            },
            "delivery_estimate": "7 days" if measurements["confidence_score"] > 0.85 else "10-14 days",
            "customer_id": customer_data.get("customer_id", f"demo_{random.randint(1000, 9999)}")
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Measurement failed: {str(e)}")

@app.get("/patterns/recommend/{customer_id}")
async def recommend_patterns(customer_id: str):
    """
    Recommend biomimicry patterns based on body measurements
    """
    # Generate sample measurements for the customer
    measurements = measurement_system.generate_sample_measurements()
    
    # Pattern recommendations based on body type
    patterns = []
    
    if measurements["chest"] > measurements["waist"] + 4:
        patterns.append({
            "name": "Vertical Flow Lines",
            "description": "Elongating patterns inspired by tree bark",
            "suitability": "Creates visual length",
            "fabric_id": "tree-rings-1"
        })
    
    if measurements["hips"] > measurements["waist"] + 3:
        patterns.append({
            "name": "Honeycomb Hexagons", 
            "description": "Geometric patterns that add structure",
            "suitability": "Balances proportions",
            "fabric_id": "honeycomb-1"
        })
    
    patterns.append({
        "name": "Wave Ripples",
        "description": "Flowing water-inspired patterns",
        "suitability": "Universal flattering design",
        "fabric_id": "wave-ripple-1"
    })
    
    return {
        "customer_id": customer_id,
        "recommended_patterns": patterns,
        "measurements_summary": {
            "body_type": "balanced" if abs(measurements["chest"] - measurements["hips"]) < 2 else "varied",
            "fit_preference": "structured" if measurements["chest"] > 38 else "flowing"
        }
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=4000)
