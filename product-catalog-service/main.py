"""
Sutraka Product Catalog API
RESTful API for managing 200+ clothing variations
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import uvicorn
from product_catalog import ProductCatalog, FabricType, ColorFamily, FitType, DesignPattern

app = FastAPI(
    title="Sutraka Product Catalog API",
    description="API for managing clothing variations with fabrics, designs, and customization",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize catalog
catalog = ProductCatalog()

@app.get("/")
async def root():
    return {
        "message": "Sutraka Product Catalog API",
        "total_variations": len(catalog.variations),
        "categories": ["tshirts", "shirts", "pants"],
        "features": [
            "200+ clothing variations",
            "Multiple fabric types",
            "Various patterns and colors",
            "Different fit options",
            "Customization support",
            "Size-based filtering"
        ]
    }

@app.get("/products/categories")
async def get_categories():
    """Get available product categories"""
    return {
        "categories": {
            "tshirts": {
                "count": len(catalog.get_variations_by_category("tshirts")),
                "description": "Casual t-shirts, polos, and henley shirts"
            },
            "shirts": {
                "count": len(catalog.get_variations_by_category("shirts")),
                "description": "Formal and casual shirts for professional wear"
            },
            "pants": {
                "count": len(catalog.get_variations_by_category("pants")),
                "description": "Trousers, chinos, and jeans for all occasions"
            }
        }
    }

@app.get("/products/category/{category}")
async def get_products_by_category(
    category: str,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    fabric: Optional[str] = None,
    color: Optional[str] = None,
    fit: Optional[str] = None,
    pattern: Optional[str] = None,
    price_min: Optional[int] = None,
    price_max: Optional[int] = None
):
    """Get products by category with filtering options"""
    
    # Get base variations for category
    variations = catalog.get_variations_by_category(category)
    
    if not variations:
        raise HTTPException(status_code=404, detail=f"Category '{category}' not found")
    
    # Apply filters
    if fabric:
        try:
            fabric_enum = FabricType[fabric.upper().replace(" ", "_")]
            variations = [v for v in variations if v.fabric == fabric_enum]
        except KeyError:
            raise HTTPException(status_code=400, detail=f"Invalid fabric type: {fabric}")
    
    if color:
        try:
            color_enum = ColorFamily[color.upper()]
            variations = [v for v in variations if v.color == color_enum]
        except KeyError:
            raise HTTPException(status_code=400, detail=f"Invalid color: {color}")
    
    if fit:
        try:
            fit_enum = FitType[fit.upper().replace(" ", "_")]
            variations = [v for v in variations if v.fit == fit_enum]
        except KeyError:
            raise HTTPException(status_code=400, detail=f"Invalid fit type: {fit}")
    
    if pattern:
        try:
            pattern_enum = DesignPattern[pattern.upper()]
            variations = [v for v in variations if v.pattern == pattern_enum]
        except KeyError:
            raise HTTPException(status_code=400, detail=f"Invalid pattern: {pattern}")
    
    if price_min:
        variations = [v for v in variations if v.price >= price_min]
    
    if price_max:
        variations = [v for v in variations if v.price <= price_max]
    
    # Apply pagination
    total = len(variations)
    paginated_variations = variations[offset:offset + limit]
    
    return {
        "category": category,
        "total": total,
        "limit": limit,
        "offset": offset,
        "products": [
            {
                "id": v.id,
                "name": v.name,
                "fabric": v.fabric.value,
                "pattern": v.pattern.value,
                "color": v.color.value,
                "fit": v.fit.value,
                "price": v.price,
                "description": v.description,
                "availability": v.availability,
                "lead_time_days": v.lead_time_days
            }
            for v in paginated_variations
        ]
    }

@app.get("/products/{product_id}")
async def get_product_details(product_id: str):
    """Get detailed information for a specific product"""
    variation = catalog.get_variation_by_id(product_id)
    
    if not variation:
        raise HTTPException(status_code=404, detail=f"Product '{product_id}' not found")
    
    return {
        "id": variation.id,
        "base_product_id": variation.base_product_id,
        "name": variation.name,
        "fabric": variation.fabric.value,
        "pattern": variation.pattern.value,
        "color": variation.color.value,
        "fit": variation.fit.value,
        "price": variation.price,
        "description": variation.description,
        "care_instructions": variation.care_instructions,
        "availability": variation.availability,
        "customizable": variation.customizable,
        "lead_time_days": variation.lead_time_days
    }

@app.get("/products/{product_id}/customization")
async def get_customization_options(product_id: str):
    """Get available customization options for a product"""
    variation = catalog.get_variation_by_id(product_id)
    
    if not variation:
        raise HTTPException(status_code=404, detail=f"Product '{product_id}' not found")
    
    options = catalog.get_customization_options(variation.base_product_id)
    
    return {
        "product_id": product_id,
        "base_product_id": variation.base_product_id,
        "customizable": variation.customizable,
        "options": options
    }

@app.get("/products/recommend/{size}")
async def get_size_recommendations(
    size: str,
    category: Optional[str] = None,
    limit: int = Query(10, ge=1, le=50)
):
    """Get product recommendations based on user's size"""
    
    # Size-based filtering logic
    size_preferences = {
        "XS": {"fits": [FitType.SLIM_FIT, FitType.TAILORED], "price_range": (200, 800)},
        "S": {"fits": [FitType.SLIM_FIT, FitType.REGULAR_FIT], "price_range": (250, 900)},
        "M": {"fits": [FitType.REGULAR_FIT, FitType.SLIM_FIT], "price_range": (300, 1000)},
        "L": {"fits": [FitType.REGULAR_FIT, FitType.RELAXED_FIT], "price_range": (300, 1200)},
        "XL": {"fits": [FitType.RELAXED_FIT, FitType.REGULAR_FIT], "price_range": (350, 1300)},
        "XXL": {"fits": [FitType.RELAXED_FIT, FitType.OVERSIZED], "price_range": (400, 1500)}
    }
    
    if size not in size_preferences:
        raise HTTPException(status_code=400, detail=f"Invalid size: {size}")
    
    prefs = size_preferences[size]
    variations = catalog.variations
    
    # Filter by category if specified
    if category:
        variations = catalog.get_variations_by_category(category)
    
    # Filter by preferred fits
    recommended = [
        v for v in variations 
        if v.fit in prefs["fits"] 
        and prefs["price_range"][0] <= v.price <= prefs["price_range"][1]
    ]
    
    # Sort by availability and price
    recommended.sort(key=lambda x: (not x.availability, x.price))
    
    return {
        "size": size,
        "category": category,
        "total_recommendations": len(recommended),
        "recommended_products": [
            {
                "id": v.id,
                "name": v.name,
                "fabric": v.fabric.value,
                "color": v.color.value,
                "fit": v.fit.value,
                "price": v.price,
                "availability": v.availability,
                "match_reason": f"Perfect {v.fit.value} for size {size}"
            }
            for v in recommended[:limit]
        ]
    }

@app.get("/filters/options")
async def get_filter_options():
    """Get all available filter options"""
    return {
        "fabrics": [fabric.value for fabric in FabricType],
        "colors": [color.value for color in ColorFamily],
        "fits": [fit.value for fit in FitType],
        "patterns": [pattern.value for pattern in DesignPattern],
        "price_ranges": [
            {"label": "Under ₹500", "min": 0, "max": 500},
            {"label": "₹500 - ₹1000", "min": 500, "max": 1000},
            {"label": "₹1000 - ₹1500", "min": 1000, "max": 1500},
            {"label": "Above ₹1500", "min": 1500, "max": 10000}
        ]
    }

@app.post("/products/bulk-filter")
async def bulk_filter_products(filter_request: dict):
    """Advanced bulk filtering with multiple criteria"""
    
    try:
        # Parse filters from request
        fabric = FabricType[filter_request.get("fabric", "").upper().replace(" ", "_")] if filter_request.get("fabric") else None
        color = ColorFamily[filter_request.get("color", "").upper()] if filter_request.get("color") else None
        fit = FitType[filter_request.get("fit", "").upper().replace(" ", "_")] if filter_request.get("fit") else None
        pattern = DesignPattern[filter_request.get("pattern", "").upper()] if filter_request.get("pattern") else None
        
        filtered_variations = catalog.filter_variations(
            fabric=fabric,
            color=color,
            fit=fit,
            pattern=pattern,
            price_min=filter_request.get("price_min"),
            price_max=filter_request.get("price_max")
        )
        
        return {
            "filters_applied": filter_request,
            "total_matches": len(filtered_variations),
            "products": [
                {
                    "id": v.id,
                    "name": v.name,
                    "fabric": v.fabric.value,
                    "pattern": v.pattern.value,
                    "color": v.color.value,
                    "fit": v.fit.value,
                    "price": v.price
                }
                for v in filtered_variations
            ]
        }
        
    except KeyError as e:
        raise HTTPException(status_code=400, detail=f"Invalid filter option: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Filter processing error: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=4001)
