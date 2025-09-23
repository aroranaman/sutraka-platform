"""
Sutraka Visual Showcase API
Realistic product visualization and customization journey
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional, Dict
import uvicorn
from product_visualizer import ProductVisualizer, VisualizationType

app = FastAPI(
    title="Sutraka Visual Showcase API",
    description="Realistic product visualization with fabric stories and customization journey",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize visualizer
visualizer = ProductVisualizer()

@app.get("/")
async def root():
    return {
        "message": "Sutraka Visual Showcase API",
        "features": [
            "Realistic product visualization",
            "Fabric stories and properties",
            "Interactive customization journey",
            "3D product previews",
            "Artisan and sustainability stories",
            "Regional preferences integration"
        ]
    }

@app.get("/showcase/{product_id}")
async def get_product_showcase(
    product_id: str,
    fabric: str = "premium_cotton",
    color: str = "blue",
    fit: str = "slim_fit"
):
    """Get comprehensive product showcase with realistic visualization"""
    try:
        showcase = visualizer.generate_product_showcase(product_id, fabric, color, fit)
        
        return {
            "product_id": showcase.product_id,
            "images": {
                "main": showcase.base_image_url,
                "fabric_swatch": showcase.fabric_swatch_url,
                "worn_preview": showcase.worn_preview_url,
                "details": showcase.detail_urls
            },
            "fabric": {
                "name": showcase.fabric_properties.name,
                "texture": showcase.fabric_properties.texture,
                "weight": showcase.fabric_properties.weight,
                "drape": showcase.fabric_properties.drape,
                "seasonality": showcase.fabric_properties.seasonality,
                "care": showcase.fabric_properties.care_complexity,
                "origin": showcase.fabric_properties.origin,
                "sustainability": showcase.fabric_properties.sustainability,
                "weave_pattern": showcase.fabric_properties.weave_pattern
            },
            "color_variants": showcase.color_variants,
            "size_fit_guide": showcase.size_fit_guide,
            "customization_options": showcase.customization_preview
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Showcase generation failed: {str(e)}")

@app.get("/fabrics")
async def get_all_fabrics():
    """Get all available fabrics with properties"""
    fabrics = []
    
    for key, fabric in visualizer.fabric_database.items():
        fabrics.append({
            "key": key,
            "name": fabric.name,
            "texture": fabric.texture,
            "weight": fabric.weight,
            "price_tier": fabric.price_tier,
            "origin": fabric.origin,
            "sustainability": fabric.sustainability,
            "care_complexity": fabric.care_complexity,
            "seasonality": fabric.seasonality
        })
    
    return {"fabrics": fabrics}

@app.get("/fabric/{fabric_key}/story")
async def get_fabric_story(fabric_key: str):
    """Get detailed fabric story for engagement"""
    story = visualizer.get_fabric_story(fabric_key)
    
    if not story:
        raise HTTPException(status_code=404, detail=f"Fabric story not found for {fabric_key}")
    
    fabric_props = visualizer.fabric_database.get(fabric_key)
    
    return {
        "fabric_key": fabric_key,
        "fabric_name": fabric_props.name if fabric_props else "Unknown",
        "story": story,
        "properties": {
            "texture": fabric_props.texture,
            "weight": fabric_props.weight,
            "drape": fabric_props.drape,
            "care": fabric_props.care_complexity,
            "origin": fabric_props.origin,
            "sustainability": fabric_props.sustainability
        } if fabric_props else {}
    }

@app.get("/customization-journey")
async def get_customization_journey():
    """Get step-by-step customization journey"""
    journey_steps = visualizer.generate_product_journey_steps()
    
    return {
        "total_steps": len(journey_steps),
        "estimated_time": "15-20 minutes",
        "journey": journey_steps
    }

@app.get("/regional-insights")
async def get_regional_insights(region: Optional[str] = None):
    """Get regional preferences and insights"""
    insights = visualizer.indian_market_insights
    
    if region and region.lower() in insights["regional_preferences"]:
        return {
            "region": region,
            "preferences": insights["regional_preferences"][region.lower()],
            "size_distribution": insights["size_distribution"],
            "price_sensitivity": insights["price_sensitivity"]
        }
    
    return {
        "all_regions": insights["regional_preferences"],
        "size_distribution": insights["size_distribution"],
        "price_sensitivity": insights["price_sensitivity"]
    }

@app.post("/virtual-tryOn")
async def virtual_try_on(request: dict):
    """Generate virtual try-on preview"""
    try:
        user_measurements = request.get("measurements", {})
        product_details = request.get("product", {})
        
        # Simulate virtual try-on logic
        fit_analysis = {
            "fit_score": 85,  # Out of 100
            "fit_issues": [],
            "recommendations": []
        }
        
        # Analyze fit based on measurements
        if user_measurements.get("chest") and product_details.get("size"):
            chest_measurement = user_measurements["chest"]
            selected_size = product_details["size"]
            
            size_ranges = {
                "S": (36, 38), "M": (38, 40), "L": (40, 42), "XL": (42, 44)
            }
            
            if selected_size in size_ranges:
                min_chest, max_chest = size_ranges[selected_size]
                if chest_measurement < min_chest:
                    fit_analysis["fit_issues"].append("Selected size may be loose in chest")
                    fit_analysis["recommendations"].append("Consider size S for better fit")
                    fit_analysis["fit_score"] = 75
                elif chest_measurement > max_chest:
                    fit_analysis["fit_issues"].append("Selected size may be tight in chest")
                    fit_analysis["recommendations"].append("Consider size L for comfort")
                    fit_analysis["fit_score"] = 75
        
        return {
            "fit_analysis": fit_analysis,
            "preview_url": f"/virtual-preview/{product_details.get('id', 'default')}.jpg",
            "recommendations": {
                "size_recommendation": "M",  # Based on analysis
                "style_tips": [
                    "This fit works well for business casual",
                    "Pair with dark trousers for formal look",
                    "Roll sleeves for casual styling"
                ]
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Virtual try-on failed: {str(e)}")

@app.get("/customization/{product_id}/preview")
async def get_customization_preview(
    product_id: str,
    fabric: str = "premium_cotton",
    color: str = "blue",
    collar: Optional[str] = None,
    cuff: Optional[str] = None,
    monogram: Optional[str] = None
):
    """Get realistic preview of customized product"""
    
    customizations_applied = []
    additional_cost = 0
    delivery_impact = 0
    
    # Build customization details
    if collar:
        customizations_applied.append(f"Collar: {collar}")
        additional_cost += 99
    
    if cuff:
        customizations_applied.append(f"Cuff: {cuff}")
        additional_cost += 149
    
    if monogram:
        customizations_applied.append(f"Monogram: {monogram}")
        additional_cost += 199
        delivery_impact += 3
    
    # Generate preview URL
    preview_components = [product_id, fabric, color]
    if collar:
        preview_components.append(f"collar-{collar}")
    if cuff:
        preview_components.append(f"cuff-{cuff}")
    
    preview_url = f"/previews/{'_'.join(preview_components)}.jpg"
    
    return {
        "product_id": product_id,
        "customizations": customizations_applied,
        "preview_url": preview_url,
        "cost_impact": {
            "additional_cost": additional_cost,
            "currency": "INR"
        },
        "delivery_impact": {
            "additional_days": delivery_impact,
            "estimated_delivery": f"{7 + delivery_impact} days"
        },
        "artisan_note": "Your custom piece will be crafted by master artisan Ramesh Kumar with 15+ years of experience"
    }

@app.get("/size-guide/{product_type}")
async def get_detailed_size_guide(product_type: str, fabric: Optional[str] = None):
    """Get detailed size guide with fabric-specific information"""
    
    base_guides = {
        "shirt": {
            "measurement_guide": {
                "chest": {
                    "how_to_measure": "Measure around the fullest part of your chest",
                    "fit_impact": "Most important measurement for comfort"
                },
                "waist": {
                    "how_to_measure": "Measure around your natural waistline",
                    "fit_impact": "Determines shirt silhouette"
                },
                "sleeve": {
                    "how_to_measure": "From shoulder point to desired cuff position",
                    "fit_impact": "Professional appearance"
                }
            },
            "fit_types": {
                "slim_fit": {
                    "description": "Closer to body, modern silhouette",
                    "chest_allowance": "4-6 inches",
                    "best_for": "Athletic builds, formal occasions"
                },
                "regular_fit": {
                    "description": "Classic comfortable fit",
                    "chest_allowance": "6-8 inches", 
                    "best_for": "All body types, versatile wear"
                },
                "relaxed_fit": {
                    "description": "Loose, comfortable drape",
                    "chest_allowance": "8-10 inches",
                    "best_for": "Casual wear, layering"
                }
            }
        }
    }
    
    guide = base_guides.get(product_type, base_guides["shirt"])
    
    # Add fabric-specific adjustments
    if fabric:
        fabric_props = visualizer.fabric_database.get(fabric)
        if fabric_props:
            guide["fabric_notes"] = {
                "shrinkage": f"This fabric may {visualizer._get_shrinkage_info(fabric_props)}",
                "drape": f"Drape: {fabric_props.drape}",
                "care_impact": fabric_props.care_complexity
            }
    
    return guide

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=4003)
