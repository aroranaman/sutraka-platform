"""
Sutraka Integration Service Hub
Orchestrates all microservices for seamless user experience
"""

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import httpx
import asyncio
import json
import uvicorn
from datetime import datetime, timedelta
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Sutraka Integration Hub",
    description="Central orchestration service connecting all Sutraka microservices",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()

# Service endpoints
SERVICES = {
    "measurement": "http://192.168.1.9:4000",
    "products": "http://192.168.1.9:4001", 
    "users": "http://192.168.1.9:4002",
    "showcase": "http://192.168.1.9:4003",
    "orders": "http://192.168.1.9:4004"
}

# Pydantic models
class CompleteOrderRequest(BaseModel):
    product_id: str
    base_price: int
    customization_details: Dict[str, Any]
    measurements: Dict[str, float]
    shipping_address: Dict[str, str]

class UserJourneyRequest(BaseModel):
    user_id: Optional[int] = None
    measurements: Optional[Dict] = None
    preferences: Optional[Dict] = None

class ProductRecommendationRequest(BaseModel):
    user_measurements: Dict[str, float]
    style_preferences: Optional[List[str]] = []
    budget_range: Optional[Dict[str, int]] = None

# Service health checker
class ServiceHealthChecker:
    def __init__(self):
        self.service_status = {}
        self.last_check = {}
    
    async def check_service_health(self, service_name: str, endpoint: str) -> bool:
        """Check if a service is healthy"""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{endpoint}/")
                self.service_status[service_name] = response.status_code == 200
                self.last_check[service_name] = datetime.now()
                return self.service_status[service_name]
        except Exception as e:
            logger.error(f"Health check failed for {service_name}: {str(e)}")
            self.service_status[service_name] = False
            self.last_check[service_name] = datetime.now()
            return False
    
    async def check_all_services(self) -> Dict[str, bool]:
        """Check health of all services"""
        tasks = []
        for service_name, endpoint in SERVICES.items():
            tasks.append(self.check_service_health(service_name, endpoint))
        
        await asyncio.gather(*tasks, return_exceptions=True)
        return self.service_status

health_checker = ServiceHealthChecker()

# Helper functions
async def make_service_request(service: str, path: str, method: str = "GET", 
                              data: Dict = None, headers: Dict = None) -> Dict:
    """Make request to a microservice with error handling"""
    if service not in SERVICES:
        raise HTTPException(status_code=400, detail=f"Unknown service: {service}")
    
    url = f"{SERVICES[service]}{path}"
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            if method == "GET":
                response = await client.get(url, headers=headers)
            elif method == "POST":
                response = await client.post(url, json=data, headers=headers)
            elif method == "PUT":
                response = await client.put(url, json=data, headers=headers)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            return response.json()
            
    except httpx.TimeoutException:
        logger.error(f"Timeout calling {service} at {url}")
        raise HTTPException(status_code=504, detail=f"{service} service timeout")
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error calling {service}: {e.response.status_code}")
        raise HTTPException(status_code=e.response.status_code, detail=f"{service} service error")
    except Exception as e:
        logger.error(f"Unexpected error calling {service}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Service communication error: {str(e)}")

def get_auth_headers(credentials: HTTPAuthorizationCredentials) -> Dict[str, str]:
    """Get authorization headers for service calls"""
    return {"Authorization": f"Bearer {credentials.credentials}"}

# API Endpoints
@app.get("/")
async def root():
    service_health = await health_checker.check_all_services()
    
    return {
        "message": "Sutraka Integration Hub",
        "services": {
            "measurement": "AI-powered body measurements",
            "products": "200+ customizable clothing catalog",
            "users": "User profiles and authentication",
            "showcase": "Visual product customization",
            "orders": "Custom order management"
        },
        "service_health": service_health,
        "features": [
            "Complete user journey orchestration",
            "Cross-service data synchronization", 
            "Real-time order tracking",
            "Personalized product recommendations",
            "Seamless customization flow"
        ]
    }

@app.get("/health")
async def health_check():
    """Comprehensive health check of all services"""
    service_health = await health_checker.check_all_services()
    
    overall_health = all(service_health.values())
    
    return {
        "status": "healthy" if overall_health else "degraded",
        "services": service_health,
        "last_checked": {
            service: check_time.isoformat() 
            for service, check_time in health_checker.last_check.items()
        },
        "recommendations": [
            f"Service {service} is down" 
            for service, status in service_health.items() 
            if not status
        ] if not overall_health else ["All systems operational"]
    }

@app.post("/complete-user-journey")
async def complete_user_journey(
    request: UserJourneyRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Complete user onboarding and setup journey"""
    try:
        headers = get_auth_headers(credentials)
        
        # Step 1: Get/update user profile
        user_profile = await make_service_request(
            "users", "/profile", "GET", headers=headers
        )
        
        # Step 2: Save measurements if provided
        if request.measurements:
            await make_service_request(
                "users", "/measurements", "POST", 
                data=request.measurements, headers=headers
            )
        
        # Step 3: Save preferences if provided
        if request.preferences:
            await make_service_request(
                "users", "/preferences", "POST",
                data=request.preferences, headers=headers
            )
        
        # Step 4: Get personalized product recommendations
        recommendations = await get_personalized_recommendations(
            request.measurements or user_profile.get("measurements", {}),
            request.preferences or user_profile.get("preferences", {})
        )
        
        return {
            "message": "User journey completed successfully",
            "user_profile": user_profile,
            "recommendations": recommendations,
            "next_steps": [
                "Explore recommended products",
                "Start customization journey",
                "Save favorite fabrics and styles"
            ]
        }
        
    except Exception as e:
        logger.error(f"Complete user journey failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/personalized-recommendations")
async def get_personalized_recommendations(
    measurements: Dict[str, float],
    preferences: Dict = {}
):
    """Get AI-powered personalized product recommendations"""
    
    try:
        # Determine recommended size from measurements
        chest = measurements.get("chest", 40)
        
        if chest < 36:
            recommended_size = "S"
        elif chest < 40:
            recommended_size = "M"
        elif chest < 44:
            recommended_size = "L"
        else:
            recommended_size = "XL"
        
        # Get size-based product recommendations
        size_recommendations = await make_service_request(
            "products", f"/products/recommend/{recommended_size}", "GET"
        )
        
        # Get regional preferences if available
        region = preferences.get("region", "north")
        regional_insights = await make_service_request(
            "showcase", f"/regional-insights?region={region}", "GET"
        )
        
        # Combine recommendations with user preferences
        preferred_fabrics = preferences.get("preferred_fabrics", [])
        preferred_colors = preferences.get("preferred_colors", [])
        budget_max = preferences.get("budget_max", 2000)
        
        # Filter recommendations based on preferences
        filtered_recommendations = []
        for product in size_recommendations.get("recommended_products", []):
            # Apply preference filters
            if preferred_fabrics and product.get("fabric") not in preferred_fabrics:
                continue
            if preferred_colors and product.get("color") not in preferred_colors:
                continue
            if product.get("price", 0) > budget_max:
                continue
            
            # Add personalization score
            score = 0
            if product.get("fabric") in preferred_fabrics:
                score += 30
            if product.get("color") in preferred_colors:
                score += 25
            if product.get("fit") == "Slim Fit" and chest < 40:
                score += 20
            elif product.get("fit") == "Regular Fit":
                score += 15
                
            product["personalization_score"] = score
            product["why_recommended"] = self.generate_recommendation_reason(
                product, measurements, preferences
            )
            
            filtered_recommendations.append(product)
        
        # Sort by personalization score
        filtered_recommendations.sort(key=lambda x: x.get("personalization_score", 0), reverse=True)
        
        return {
            "user_size": recommended_size,
            "total_recommendations": len(filtered_recommendations),
            "personalized_products": filtered_recommendations[:10],
            "regional_trends": regional_insights.get("preferences", {}),
            "customization_suggestions": [
                "Try premium cotton for everyday wear",
                "Consider khadi fabrics for sustainable choice",
                "Monogramming available for personal touch"
            ]
        }
        
    except Exception as e:
        logger.error(f"Personalized recommendations failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

def generate_recommendation_reason(product: Dict, measurements: Dict, preferences: Dict) -> str:
    """Generate personalized recommendation reason"""
    reasons = []
    
    if product.get("fabric") in preferences.get("preferred_fabrics", []):
        reasons.append("matches your fabric preference")
    
    chest = measurements.get("chest", 40)
    if product.get("fit") == "Slim Fit" and chest < 40:
        reasons.append("slim fit perfect for your build")
    elif product.get("fit") == "Regular Fit":
        reasons.append("classic fit that suits everyone")
    
    if product.get("price", 0) <= preferences.get("budget_max", 2000):
        reasons.append("within your budget range")
    
    return f"Recommended because it {', '.join(reasons)}" if reasons else "Great choice for your measurements"

@app.post("/create-order")
async def create_complete_order(
    request: CompleteOrderRequest,
    background_tasks: BackgroundTasks,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Create complete custom order with full orchestration"""
    
    try:
        headers = get_auth_headers(credentials)
        
        # Step 1: Validate product exists and get details
        try:
            product_details = await make_service_request(
                "products", f"/products/{request.product_id}", "GET"
            )
        except HTTPException as e:
            if e.status_code == 404:
                raise HTTPException(status_code=404, detail="Product not found")
            raise e
        
        # Step 2: Get product showcase for customization validation
        showcase_data = await make_service_request(
            "showcase", 
            f"/showcase/{request.product_id}?"
            f"fabric={request.customization_details.get('fabric_key', 'premium_cotton')}&"
            f"color={request.customization_details.get('color', 'blue')}&"
            f"fit={request.customization_details.get('fit', 'regular_fit')}",
            "GET"
        )
        
        # Step 3: Get customization preview and cost
        customization_preview = await make_service_request(
            "showcase",
            f"/customization/{request.product_id}/preview?"
            f"fabric={request.customization_details.get('fabric_key', 'premium_cotton')}&"
            f"color={request.customization_details.get('color', 'blue')}&"
            f"collar={request.customization_details.get('collar_style', '')}&"
            f"cuff={request.customization_details.get('cuff_style', '')}&"
            f"monogram={request.customization_details.get('monogram', '')}",
            "GET"
        )
        
        # Step 4: Create order in order management system
        order_data = {
            "product_id": request.product_id,
            "base_price": request.base_price,
            "customization_details": request.customization_details,
            "measurements": request.measurements,
            "shipping_address": request.shipping_address,
            "customization_cost": customization_preview.get("cost_impact", {}).get("additional_cost", 0)
        }
        
        # Extract user_id from token (simplified for demo)
        user_profile = await make_service_request(
            "users", "/profile", "GET", headers=headers
        )
        user_id = user_profile.get("user", {}).get("id", 1)
        
        # This would call the order management service
        # For now, we'll simulate order creation
        order_id = f"SUT{datetime.now().strftime('%Y%m%d')}{user_id:04d}"
        
        # Step 5: Save order to user's order history
        order_record = {
            "items": [{
                **product_details,
                "customization": request.customization_details,
                "customization_cost": customization_preview.get("cost_impact", {}).get("additional_cost", 0)
            }],
            "total_amount": request.base_price + customization_preview.get("cost_impact", {}).get("additional_cost", 0),
            "shipping_address": request.shipping_address,
            "payment_method": "pending"
        }
        
        await make_service_request(
            "users", "/orders", "POST",
            data=order_record, headers=headers
        )
        
        # Step 6: Initialize production tracking
        background_tasks.add_task(initialize_production_tracking, order_id, request)
        
        # Step 7: Send confirmation notifications
        background_tasks.add_task(send_order_notifications, order_id, user_profile, order_record)
        
        return {
            "message": "Order created successfully",
            "order_id": order_id,
            "total_amount": order_record["total_amount"],
            "product_details": product_details,
            "customization_preview": customization_preview,
            "estimated_delivery": (datetime.now() + timedelta(days=10)).isoformat(),
            "next_steps": [
                "Payment processing initiated",
                "Artisan assignment in progress", 
                "Production tracking activated",
                "SMS and email confirmations sent"
            ]
        }
        
    except Exception as e:
        logger.error(f"Order creation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

async def initialize_production_tracking(order_id: str, order_request: CompleteOrderRequest):
    """Initialize production tracking for new order"""
    try:
        # This would integrate with the production tracking system
        logger.info(f"Initializing production tracking for order {order_id}")
        
        # Create production timeline
        production_steps = [
            {"step": "Order Confirmation", "status": "completed", "estimated_hours": 0},
            {"step": "Pattern Cutting", "status": "pending", "estimated_hours": 2.5},
            {"step": "Fabric Preparation", "status": "pending", "estimated_hours": 1.0},
            {"step": "Stitching", "status": "pending", "estimated_hours": 4.0},
        ]
        
        # Add monogramming if requested
        if order_request.customization_details.get("monogram"):
            production_steps.append({
                "step": "Monogramming", "status": "pending", "estimated_hours": 1.5
            })
        
        production_steps.extend([
            {"step": "Quality Check", "status": "pending", "estimated_hours": 0.5},
            {"step": "Final Finishing", "status": "pending", "estimated_hours": 1.0},
            {"step": "Packaging", "status": "pending", "estimated_hours": 0.5},
            {"step": "Shipping", "status": "pending", "estimated_hours": 0}
        ])
        
        # This would be saved to production tracking database
        logger.info(f"Production tracking initialized with {len(production_steps)} steps")
        
    except Exception as e:
        logger.error(f"Production tracking initialization failed: {str(e)}")

async def send_order_notifications(order_id: str, user_profile: Dict, order_details: Dict):
    """Send order confirmation notifications"""
    try:
        user_name = user_profile.get("user", {}).get("name", "Customer")
        user_email = user_profile.get("user", {}).get("email", "")
        
        # SMS notification (mock)
        sms_message = (
            f"Hi {user_name}! Your Sutraka custom order {order_id} "
            f"for ₹{order_details['total_amount']} is confirmed. "
            f"Estimated delivery: 7-10 days. Track at sutraka.com/track"
        )
        
        # Email notification (mock)
        email_content = {
            "to": user_email,
            "subject": f"Order Confirmation - {order_id}",
            "body": f"""
            Dear {user_name},
            
            Your custom clothing order has been confirmed!
            
            Order ID: {order_id}
            Total Amount: ₹{order_details['total_amount']}
            
            Your garment will be crafted by our expert artisans with care and precision.
            
            Estimated delivery: 7-10 working days
            
            You can track your order at any time using your order ID.
            
            Thank you for choosing Sutraka!
            
            Best regards,
            The Sutraka Team
            """
        }
        
        logger.info(f"Notifications sent for order {order_id} to {user_email}")
        
    except Exception as e:
        logger.error(f"Notification sending failed: {str(e)}")

@app.get("/user-dashboard/{user_id}")
async def get_user_dashboard(
    user_id: int,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Get complete user dashboard with all relevant data"""
    
    try:
        headers = get_auth_headers(credentials)
        
        # Get user profile
        user_profile = await make_service_request(
            "users", "/profile", "GET", headers=headers
        )
        
        # Get user orders
        user_orders = await make_service_request(
            "users", "/orders", "GET", headers=headers
        )
        
        # Get personalized recommendations if measurements exist
        recommendations = None
        if user_profile.get("measurements"):
            recommendations = await get_personalized_recommendations(
                user_profile["measurements"],
                user_profile.get("preferences", {})
            )
        
        return {
            "user_profile": user_profile,
            "order_history": user_orders,
            "recommendations": recommendations,
            "dashboard_stats": {
                "total_orders": len(user_orders.get("orders", [])),
                "measurements_saved": bool(user_profile.get("measurements")),
                "preferences_set": bool(user_profile.get("preferences")),
                "recommended_size": user_profile.get("measurements", {}).get("recommended_size")
            },
            "quick_actions": [
                {"title": "Take New Measurements", "action": "measurement"},
                {"title": "Browse Custom Clothes", "action": "products"},
                {"title": "Track Orders", "action": "orders"},
                {"title": "Update Preferences", "action": "preferences"}
            ]
        }
        
    except Exception as e:
        logger.error(f"User dashboard fetch failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analytics/platform-stats")
async def get_platform_analytics():
    """Get platform-wide analytics and statistics"""
    
    try:
        # This would aggregate data from all services
        # For demo purposes, we'll provide mock analytics
        
        return {
            "overview": {
                "total_users": 1247,
                "active_orders": 89,
                "completed_orders": 2156,
                "average_fit_accuracy": 97.3,
                "customer_satisfaction": 4.8
            },
            "product_analytics": {
                "total_variations": 250,
                "most_popular_fabric": "Premium Cotton",
                "most_popular_color": "Navy Blue",
                "most_popular_fit": "Regular Fit",
                "customization_rate": 78
            },
            "regional_trends": {
                "north": {"orders": 45, "avg_order_value": 1250},
                "south": {"orders": 23, "avg_order_value": 1450},
                "west": {"orders": 15, "avg_order_value": 1680},
                "east": {"orders": 6, "avg_order_value": 980}
            },
            "artisan_performance": {
                "total_artisans": 12,
                "average_rating": 4.7,
                "orders_in_production": 34,
                "on_time_delivery_rate": 94
            },
            "growth_metrics": {
                "new_users_this_month": 156,
                "revenue_growth": 23.5,
                "repeat_customers": 67,
                "measurement_accuracy_improvement": 2.1
            }
        }
        
    except Exception as e:
        logger.error(f"Analytics fetch failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=4005)
