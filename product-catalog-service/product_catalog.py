"""
Sutraka Product Catalog - 200+ Clothing Variations
Includes fabrics, designs, colors, patterns, fits, and customization options
"""

import json
from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum

class FabricType(Enum):
    COTTON = "Cotton"
    LINEN = "Linen" 
    SILK = "Silk"
    WOOL = "Wool"
    POLYESTER = "Polyester"
    COTTON_BLEND = "Cotton Blend"
    DENIM = "Denim"
    KHAKI = "Khaki"
    FLANNEL = "Flannel"
    OXFORD = "Oxford"
    POPLIN = "Poplin"
    CHAMBRAY = "Chambray"
    TWILL = "Twill"
    JERSEY = "Jersey"
    CHIFFON = "Chiffon"

class DesignPattern(Enum):
    SOLID = "Solid"
    STRIPED = "Striped"
    CHECKED = "Checked"
    PLAID = "Plaid"
    FLORAL = "Floral"
    GEOMETRIC = "Geometric"
    PAISLEY = "Paisley"
    DOTTED = "Dotted"
    ABSTRACT = "Abstract"
    VINTAGE = "Vintage"
    MINIMALIST = "Minimalist"
    ETHNIC = "Ethnic"

class FitType(Enum):
    SLIM_FIT = "Slim Fit"
    REGULAR_FIT = "Regular Fit"
    RELAXED_FIT = "Relaxed Fit"
    OVERSIZED = "Oversized"
    TAILORED = "Tailored"
    ATHLETIC_FIT = "Athletic Fit"

class ColorFamily(Enum):
    WHITE = "White"
    BLACK = "Black"
    BLUE = "Blue"
    RED = "Red"
    GREEN = "Green"
    YELLOW = "Yellow"
    ORANGE = "Orange"
    PURPLE = "Purple"
    PINK = "Pink"
    BROWN = "Brown"
    GRAY = "Gray"
    NAVY = "Navy"
    BEIGE = "Beige"
    MAROON = "Maroon"

@dataclass
class ProductVariation:
    id: str
    base_product_id: str
    name: str
    fabric: FabricType
    pattern: DesignPattern
    color: ColorFamily
    fit: FitType
    price: int
    description: str
    care_instructions: str
    availability: bool = True
    customizable: bool = True
    lead_time_days: int = 7

class ProductCatalog:
    def __init__(self):
        self.variations = self._generate_all_variations()
    
    def _generate_all_variations(self) -> List[ProductVariation]:
        """Generate 200+ product variations"""
        variations = []
        
        # T-SHIRTS (80+ variations)
        tshirt_bases = [
            ("basic-tee", "Classic T-Shirt", 299),
            ("v-neck-tee", "V-Neck T-Shirt", 349),
            ("polo-shirt", "Polo Shirt", 599),
            ("henley", "Henley Shirt", 449),
        ]
        
        for base_id, base_name, base_price in tshirt_bases:
            for fabric in [FabricType.COTTON, FabricType.COTTON_BLEND, FabricType.JERSEY]:
                for pattern in [DesignPattern.SOLID, DesignPattern.STRIPED, DesignPattern.CHECKED]:
                    for color in [ColorFamily.WHITE, ColorFamily.BLACK, ColorFamily.BLUE, ColorFamily.RED, ColorFamily.GREEN]:
                        for fit in [FitType.SLIM_FIT, FitType.REGULAR_FIT]:
                            variation_id = f"{base_id}-{fabric.name.lower()}-{pattern.name.lower()}-{color.name.lower()}-{fit.name.lower()}"
                            
                            variations.append(ProductVariation(
                                id=variation_id,
                                base_product_id=base_id,
                                name=f"{base_name} - {fabric.value} {pattern.value} {color.value} {fit.value}",
                                fabric=fabric,
                                pattern=pattern,
                                color=color,
                                fit=fit,
                                price=base_price + self._calculate_fabric_premium(fabric) + self._calculate_pattern_premium(pattern),
                                description=f"Premium {fabric.value} {base_name.lower()} in {color.value.lower()} with {pattern.value.lower()} pattern. {fit.value} for perfect comfort.",
                                care_instructions=self._get_care_instructions(fabric),
                                lead_time_days=5 if fabric in [FabricType.COTTON, FabricType.COTTON_BLEND] else 7
                            ))
        
        # SHIRTS (80+ variations)
        shirt_bases = [
            ("formal-shirt", "Formal Shirt", 899),
            ("casual-shirt", "Casual Shirt", 799),
            ("dress-shirt", "Dress Shirt", 999),
            ("oxford-shirt", "Oxford Shirt", 849),
        ]
        
        for base_id, base_name, base_price in shirt_bases:
            for fabric in [FabricType.COTTON, FabricType.LINEN, FabricType.OXFORD, FabricType.POPLIN]:
                for pattern in [DesignPattern.SOLID, DesignPattern.STRIPED, DesignPattern.CHECKED, DesignPattern.PLAID]:
                    for color in [ColorFamily.WHITE, ColorFamily.BLUE, ColorFamily.BLACK, ColorFamily.GRAY, ColorFamily.PINK]:
                        for fit in [FitType.SLIM_FIT, FitType.REGULAR_FIT, FitType.TAILORED]:
                            variation_id = f"{base_id}-{fabric.name.lower()}-{pattern.name.lower()}-{color.name.lower()}-{fit.name.lower()}"
                            
                            variations.append(ProductVariation(
                                id=variation_id,
                                base_product_id=base_id,
                                name=f"{base_name} - {fabric.value} {pattern.value} {color.value} {fit.value}",
                                fabric=fabric,
                                pattern=pattern,
                                color=color,
                                fit=fit,
                                price=base_price + self._calculate_fabric_premium(fabric) + self._calculate_pattern_premium(pattern),
                                description=f"Professional {fabric.value} {base_name.lower()} in {color.value.lower()} with {pattern.value.lower()} design. {fit.value} cut for modern style.",
                                care_instructions=self._get_care_instructions(fabric),
                                lead_time_days=7 if fabric in [FabricType.LINEN, FabricType.SILK] else 5
                            ))
        
        # PANTS (60+ variations)
        pants_bases = [
            ("formal-trousers", "Formal Trousers", 1299),
            ("casual-chinos", "Casual Chinos", 899),
            ("denim-jeans", "Denim Jeans", 1199),
        ]
        
        for base_id, base_name, base_price in pants_bases:
            fabric_options = [FabricType.COTTON, FabricType.DENIM, FabricType.KHAKI] if "jeans" in base_id else [FabricType.COTTON, FabricType.COTTON_BLEND, FabricType.TWILL]
            for fabric in fabric_options:
                for pattern in [DesignPattern.SOLID, DesignPattern.CHECKED] if "formal" in base_id else [DesignPattern.SOLID]:
                    for color in [ColorFamily.BLACK, ColorFamily.NAVY, ColorFamily.GRAY, ColorFamily.BROWN, ColorFamily.BEIGE]:
                        for fit in [FitType.SLIM_FIT, FitType.REGULAR_FIT, FitType.RELAXED_FIT]:
                            variation_id = f"{base_id}-{fabric.name.lower()}-{pattern.name.lower()}-{color.name.lower()}-{fit.name.lower()}"
                            
                            variations.append(ProductVariation(
                                id=variation_id,
                                base_product_id=base_id,
                                name=f"{base_name} - {fabric.value} {pattern.value} {color.value} {fit.value}",
                                fabric=fabric,
                                pattern=pattern,
                                color=color,
                                fit=fit,
                                price=base_price + self._calculate_fabric_premium(fabric) + self._calculate_pattern_premium(pattern),
                                description=f"Premium {fabric.value} {base_name.lower()} in {color.value.lower()}. {fit.value} for all-day comfort.",
                                care_instructions=self._get_care_instructions(fabric),
                                lead_time_days=6
                            ))
        
        return variations[:250]  # Return first 250 variations for manageable catalog
    
    def _calculate_fabric_premium(self, fabric: FabricType) -> int:
        """Calculate price premium based on fabric type"""
        premiums = {
            FabricType.COTTON: 0,
            FabricType.COTTON_BLEND: 50,
            FabricType.LINEN: 200,
            FabricType.SILK: 500,
            FabricType.WOOL: 300,
            FabricType.OXFORD: 100,
            FabricType.POPLIN: 150,
            FabricType.DENIM: 100,
            FabricType.JERSEY: 0,
        }
        return premiums.get(fabric, 0)
    
    def _calculate_pattern_premium(self, pattern: DesignPattern) -> int:
        """Calculate price premium based on pattern complexity"""
        premiums = {
            DesignPattern.SOLID: 0,
            DesignPattern.STRIPED: 50,
            DesignPattern.CHECKED: 100,
            DesignPattern.PLAID: 150,
            DesignPattern.FLORAL: 200,
            DesignPattern.GEOMETRIC: 150,
        }
        return premiums.get(pattern, 0)
    
    def _get_care_instructions(self, fabric: FabricType) -> str:
        """Get care instructions based on fabric"""
        instructions = {
            FabricType.COTTON: "Machine wash cold, tumble dry low, iron medium heat",
            FabricType.LINEN: "Machine wash cold, hang dry, iron high heat while damp",
            FabricType.SILK: "Dry clean only or hand wash cold, hang dry, iron low heat",
            FabricType.WOOL: "Dry clean recommended, or hand wash cold, lay flat to dry",
            FabricType.DENIM: "Machine wash cold, tumble dry low, iron medium heat",
            FabricType.OXFORD: "Machine wash cold, tumble dry low, iron medium heat",
            FabricType.JERSEY: "Machine wash cold, tumble dry low, no ironing needed",
        }
        return instructions.get(fabric, "Follow care label instructions")
    
    def get_variations_by_category(self, category: str) -> List[ProductVariation]:
        """Get variations filtered by category"""
        category_filters = {
            "tshirts": ["basic-tee", "v-neck-tee", "polo-shirt", "henley"],
            "shirts": ["formal-shirt", "casual-shirt", "dress-shirt", "oxford-shirt"],
            "pants": ["formal-trousers", "casual-chinos", "denim-jeans"]
        }
        
        if category.lower() not in category_filters:
            return []
        
        base_ids = category_filters[category.lower()]
        return [v for v in self.variations if v.base_product_id in base_ids]
    
    def filter_variations(self, 
                         fabric: Optional[FabricType] = None,
                         color: Optional[ColorFamily] = None,
                         fit: Optional[FitType] = None,
                         pattern: Optional[DesignPattern] = None,
                         price_min: Optional[int] = None,
                         price_max: Optional[int] = None) -> List[ProductVariation]:
        """Advanced filtering of variations"""
        filtered = self.variations
        
        if fabric:
            filtered = [v for v in filtered if v.fabric == fabric]
        if color:
            filtered = [v for v in filtered if v.color == color]
        if fit:
            filtered = [v for v in filtered if v.fit == fit]
        if pattern:
            filtered = [v for v in filtered if v.pattern == pattern]
        if price_min:
            filtered = [v for v in filtered if v.price >= price_min]
        if price_max:
            filtered = [v for v in filtered if v.price <= price_max]
        
        return filtered
    
    def get_variation_by_id(self, variation_id: str) -> Optional[ProductVariation]:
        """Get specific variation by ID"""
        return next((v for v in self.variations if v.id == variation_id), None)
    
    def get_customization_options(self, base_product_id: str) -> Dict:
        """Get available customization options for a product"""
        base_variations = [v for v in self.variations if v.base_product_id == base_product_id]
        
        if not base_variations:
            return {}
        
        return {
            "fabrics": list(set(v.fabric.value for v in base_variations)),
            "colors": list(set(v.color.value for v in base_variations)),
            "patterns": list(set(v.pattern.value for v in base_variations)),
            "fits": list(set(v.fit.value for v in base_variations)),
            "price_range": {
                "min": min(v.price for v in base_variations),
                "max": max(v.price for v in base_variations)
            }
        }
    
    def to_json(self) -> str:
        """Export catalog to JSON"""
        catalog_data = {
            "total_variations": len(self.variations),
            "categories": {
                "tshirts": len(self.get_variations_by_category("tshirts")),
                "shirts": len(self.get_variations_by_category("shirts")),
                "pants": len(self.get_variations_by_category("pants"))
            },
            "variations": [
                {
                    "id": v.id,
                    "base_product_id": v.base_product_id,
                    "name": v.name,
                    "fabric": v.fabric.value,
                    "pattern": v.pattern.value,
                    "color": v.color.value,
                    "fit": v.fit.value,
                    "price": v.price,
                    "description": v.description,
                    "care_instructions": v.care_instructions,
                    "availability": v.availability,
                    "customizable": v.customizable,
                    "lead_time_days": v.lead_time_days
                }
                for v in self.variations
            ]
        }
        return json.dumps(catalog_data, indent=2)

if __name__ == "__main__":
    catalog = ProductCatalog()
    print(f"Generated {len(catalog.variations)} product variations")
    print("\nCategories:")
    print(f"T-Shirts: {len(catalog.get_variations_by_category('tshirts'))}")
    print(f"Shirts: {len(catalog.get_variations_by_category('shirts'))}")
    print(f"Pants: {len(catalog.get_variations_by_category('pants'))}")
    
    # Save to file
    with open('product_catalog.json', 'w') as f:
        f.write(catalog.to_json())
    
    print("\nCatalog saved to product_catalog.json")
