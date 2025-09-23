# Real Sutraka product catalog with actual designs

REAL_PRODUCTS = {
    "shirts": [
        {
            "id": "shirt_honeycomb_001",
            "name": "Honeycomb Pattern Shirt", 
            "description": "Cotton shirt with hexagonal honeycomb print inspired by bee structures",
            "sizes": {
                "S": {"chest": "36-38", "length": "27", "shoulder": "17"},
                "M": {"chest": "38-40", "length": "28", "shoulder": "18"},
                "L": {"chest": "40-42", "length": "29", "shoulder": "19"}
            },
            "price": 2500,
            "fabric": "100% Cotton",
            "pattern": "Geometric honeycomb in earth tones",
            "manufacturing_time": "7 days",
            "tier": "TIER_A"
        },
        {
            "id": "shirt_tree_rings_001", 
            "name": "Tree Ring Pattern Shirt",
            "description": "Flowing shirt with concentric tree growth ring patterns",
            "sizes": {
                "S": {"chest": "36-38", "length": "27", "shoulder": "17"},
                "M": {"chest": "38-40", "length": "28", "shoulder": "18"}, 
                "L": {"chest": "40-42", "length": "29", "shoulder": "19"}
            },
            "price": 2200,
            "fabric": "Cotton-Modal blend",
            "pattern": "Organic tree ring circles in brown/green",
            "manufacturing_time": "14 days",
            "tier": "TIER_B"
        }
    ],
    "dresses": [
        {
            "id": "dress_wave_001",
            "name": "Wave Ripple Dress",
            "description": "A-line dress with flowing wave patterns",
            "sizes": {
                "S": {"bust": "34-36", "waist": "28-30", "hips": "36-38", "length": "42"},
                "M": {"bust": "36-38", "waist": "30-32", "hips": "38-40", "length": "43"},
                "L": {"bust": "38-40", "waist": "32-34", "hips": "40-42", "length": "44"}
            },
            "price": 3200,
            "fabric": "Organic Cotton",
            "pattern": "Water ripple waves in blue gradient", 
            "manufacturing_time": "10 days",
            "tier": "TIER_A"
        }
    ]
}

def get_product_by_measurements(chest, waist, hips, garment_type="shirt"):
    """Find best fitting product based on measurements"""
    products = REAL_PRODUCTS.get(garment_type + "s", [])
    
    for product in products:
        for size, measurements in product["sizes"].items():
            # Parse chest range (e.g., "36-38" -> 36, 38)
            if "chest" in measurements:
                chest_range = measurements["chest"].split("-")
                min_chest = float(chest_range[0])
                max_chest = float(chest_range[1]) if len(chest_range) > 1 else min_chest + 2
                
                if min_chest <= chest <= max_chest:
                    return {
                        "product": product,
                        "recommended_size": size,
                        "fit_confidence": 0.9 if abs(chest - (min_chest + max_chest)/2) < 1 else 0.7
                    }
    
    return None

if __name__ == "__main__":
    # Test product matching
    result = get_product_by_measurements(chest=37, waist=31, hips=39)
    if result:
        print("✅ Product match:", result["product"]["name"])
        print("📏 Size:", result["recommended_size"])  
        print("🎯 Confidence:", result["fit_confidence"])
    else:
        print("❌ No matching product found")
