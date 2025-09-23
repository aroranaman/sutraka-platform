"""
Sutraka Admin Dashboard
Order tracking, artisan management, and business analytics
"""

from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import httpx
import asyncio
import uvicorn
from datetime import datetime, timedelta
import json

app = FastAPI(
    title="Sutraka Admin Dashboard",
    description="Comprehensive admin interface for order tracking and business management",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Service endpoints
SERVICES = {
    "integration": "http://192.168.1.9:4005",
    "orders": "http://192.168.1.9:4004",
    "users": "http://192.168.1.9:4002",
    "products": "http://192.168.1.9:4001"
}

# Mock data for demonstration
MOCK_ORDERS = [
    {
        "order_id": "SUT20241001",
        "customer_name": "Naman Khurana",
        "product": "Premium Cotton Formal Shirt",
        "customization": {"fabric": "Premium Cotton", "color": "Sky Blue", "monogram": "NK"},
        "artisan": "Ramesh Kumar",
        "status": "stitching",
        "progress": 60,
        "estimated_delivery": "2024-10-10",
        "total_amount": 1299,
        "created_at": "2024-10-01T10:30:00",
        "customer_measurements": {"chest": 40, "waist": 34, "height": 68}
    },
    {
        "order_id": "SUT20241002",
        "customer_name": "Priya Sharma", 
        "product": "Khadi Cotton Casual Shirt",
        "customization": {"fabric": "Khadi Cotton", "color": "White", "collar": "Band"},
        "artisan": "Lakshmi Murthy",
        "status": "quality_check",
        "progress": 90,
        "estimated_delivery": "2024-10-08",
        "total_amount": 949,
        "created_at": "2024-09-28T14:15:00",
        "customer_measurements": {"chest": 36, "waist": 30, "height": 64}
    },
    {
        "order_id": "SUT20241003",
        "customer_name": "Rajesh Patel",
        "product": "Linen Blend Summer Shirt", 
        "customization": {"fabric": "Linen Blend", "color": "Beige", "cuff": "French"},
        "artisan": "Priya Devi",
        "status": "pattern_cutting",
        "progress": 25,
        "estimated_delivery": "2024-10-12",
        "total_amount": 1449,
        "created_at": "2024-10-02T09:45:00",
        "customer_measurements": {"chest": 42, "waist": 36, "height": 70}
    }
]

MOCK_ARTISANS = [
    {
        "artisan_id": "ART001",
        "name": "Ramesh Kumar",
        "location": "Coimbatore, Tamil Nadu",
        "specialization": ["Formal Shirts", "Pattern Cutting"],
        "experience_years": 15,
        "rating": 4.8,
        "current_workload": 3,
        "capacity": 5,
        "active_orders": ["SUT20241001", "SUT20240998", "SUT20240995"],
        "completed_this_month": 12,
        "quality_score": 96,
        "on_time_delivery": 94
    },
    {
        "artisan_id": "ART002", 
        "name": "Priya Devi",
        "location": "Lucknow, Uttar Pradesh",
        "specialization": ["Embroidery", "Monogramming", "Finishing"],
        "experience_years": 12,
        "rating": 4.9,
        "current_workload": 4,
        "capacity": 6,
        "active_orders": ["SUT20241003", "SUT20240997", "SUT20240994", "SUT20240991"],
        "completed_this_month": 18,
        "quality_score": 98,
        "on_time_delivery": 96
    },
    {
        "artisan_id": "ART003",
        "name": "Suresh Patel", 
        "location": "Ahmedabad, Gujarat",
        "specialization": ["Casual Wear", "Quality Check"],
        "experience_years": 10,
        "rating": 4.7,
        "current_workload": 2,
        "capacity": 4,
        "active_orders": ["SUT20240996", "SUT20240993"],
        "completed_this_month": 8,
        "quality_score": 92,
        "on_time_delivery": 89
    },
    {
        "artisan_id": "ART004",
        "name": "Lakshmi Murthy",
        "location": "Bengaluru, Karnataka", 
        "specialization": ["Premium Finishing", "Silk Handling"],
        "experience_years": 18,
        "rating": 5.0,
        "current_workload": 2,
        "capacity": 3,
        "active_orders": ["SUT20241002", "SUT20240999"],
        "completed_this_month": 6,
        "quality_score": 99,
        "on_time_delivery": 100
    }
]

# Helper functions
async def make_service_request(service: str, path: str, method: str = "GET", data: Dict = None):
    """Make request to microservice"""
    if service not in SERVICES:
        return {"error": f"Service {service} not available"}
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            url = f"{SERVICES[service]}{path}"
            
            if method == "GET":
                response = await client.get(url)
            elif method == "POST":
                response = await client.post(url, json=data)
            else:
                return {"error": f"Method {method} not supported"}
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"Service returned {response.status_code}"}
                
    except Exception as e:
        return {"error": str(e)}

# API Endpoints
@app.get("/")
async def root():
    return {
        "message": "Sutraka Admin Dashboard",
        "features": [
            "Real-time order tracking",
            "Artisan workload management", 
            "Business analytics and insights",
            "Customer relationship management",
            "Production timeline monitoring",
            "Quality control oversight"
        ],
        "admin_modules": [
            "Orders Dashboard",
            "Artisan Management", 
            "Customer Insights",
            "Business Analytics",
            "Production Tracking",
            "Quality Assurance"
        ]
    }

@app.get("/dashboard/overview")
async def get_dashboard_overview():
    """Get comprehensive dashboard overview"""
    
    # Get platform analytics
    platform_stats = await make_service_request("integration", "/analytics/platform-stats")
    
    # Calculate additional metrics from mock data
    total_orders = len(MOCK_ORDERS)
    in_progress = len([o for o in MOCK_ORDERS if o["status"] not in ["delivered", "cancelled"]])
    avg_progress = sum(o["progress"] for o in MOCK_ORDERS) / total_orders if total_orders > 0 else 0
    
    # Artisan overview
    total_artisans = len(MOCK_ARTISANS)
    active_artisans = len([a for a in MOCK_ARTISANS if a["current_workload"] > 0])
    avg_artisan_rating = sum(a["rating"] for a in MOCK_ARTISANS) / total_artisans
    
    return {
        "business_metrics": {
            "total_revenue_today": 12450,
            "total_orders_today": 8,
            "new_customers_today": 3,
            "orders_in_progress": in_progress,
            "average_order_progress": f"{avg_progress:.1f}%"
        },
        "production_status": {
            "orders_in_cutting": len([o for o in MOCK_ORDERS if o["status"] == "pattern_cutting"]),
            "orders_in_stitching": len([o for o in MOCK_ORDERS if o["status"] == "stitching"]),
            "orders_in_finishing": len([o for o in MOCK_ORDERS if o["status"] == "finishing"]),
            "orders_ready_to_ship": len([o for o in MOCK_ORDERS if o["status"] == "quality_check"])
        },
        "artisan_overview": {
            "total_artisans": total_artisans,
            "active_artisans": active_artisans,
            "average_rating": f"{avg_artisan_rating:.1f}",
            "capacity_utilization": "73%"
        },
        "quality_metrics": {
            "measurement_accuracy": "97.3%",
            "customer_satisfaction": "4.8/5",
            "on_time_delivery": "94%",
            "return_rate": "2.1%"
        },
        "alerts": [
            {"type": "warning", "message": "Artisan ART003 has low on-time delivery rate"},
            {"type": "info", "message": "5 orders approaching delivery deadline"},
            {"type": "success", "message": "Customer satisfaction increased by 0.3 points"}
        ]
    }

@app.get("/orders")
async def get_all_orders(
    status: Optional[str] = None,
    artisan: Optional[str] = None,
    limit: int = 50,
    offset: int = 0
):
    """Get orders with filtering and pagination"""
    
    filtered_orders = MOCK_ORDERS.copy()
    
    # Apply filters
    if status:
        filtered_orders = [o for o in filtered_orders if o["status"] == status]
    
    if artisan:
        filtered_orders = [o for o in filtered_orders if o["artisan"] == artisan]
    
    # Apply pagination
    paginated_orders = filtered_orders[offset:offset + limit]
    
    # Add additional details for each order
    enriched_orders = []
    for order in paginated_orders:
        # Calculate days since order
        created_date = datetime.fromisoformat(order["created_at"])
        days_since_order = (datetime.now() - created_date).days
        
        # Calculate delivery timeline
        delivery_date = datetime.fromisoformat(order["estimated_delivery"])
        days_to_delivery = (delivery_date - datetime.now()).days
        
        enriched_order = {
            **order,
            "days_since_order": days_since_order,
            "days_to_delivery": days_to_delivery,
            "urgency": "high" if days_to_delivery <= 2 else "medium" if days_to_delivery <= 5 else "low",
            "production_timeline": generate_production_timeline(order["status"], order["progress"])
        }
        
        enriched_orders.append(enriched_order)
    
    return {
        "total_orders": len(filtered_orders),
        "orders": enriched_orders,
        "summary": {
            "pending": len([o for o in filtered_orders if o["status"] in ["confirmed", "pattern_cutting"]]),
            "in_production": len([o for o in filtered_orders if o["status"] in ["stitching", "quality_check"]]),
            "ready_to_ship": len([o for o in filtered_orders if o["status"] == "finishing"]),
            "completed": len([o for o in filtered_orders if o["status"] == "delivered"])
        }
    }

def generate_production_timeline(current_status: str, progress: int) -> List[Dict]:
    """Generate production timeline for an order"""
    
    statuses = [
        {"step": "Order Confirmed", "status": "completed"},
        {"step": "Pattern Cutting", "status": "completed" if progress > 20 else "pending"},
        {"step": "Fabric Preparation", "status": "completed" if progress > 40 else "pending"},
        {"step": "Stitching", "status": "in_progress" if current_status == "stitching" else "completed" if progress > 60 else "pending"},
        {"step": "Quality Check", "status": "in_progress" if current_status == "quality_check" else "completed" if progress > 80 else "pending"},
        {"step": "Final Finishing", "status": "in_progress" if current_status == "finishing" else "completed" if progress > 90 else "pending"},
        {"step": "Packaging", "status": "completed" if progress > 95 else "pending"},
        {"step": "Shipped", "status": "completed" if current_status == "delivered" else "pending"}
    ]
    
    return statuses

@app.get("/orders/{order_id}")
async def get_order_details(order_id: str):
    """Get detailed order information"""
    
    order = next((o for o in MOCK_ORDERS if o["order_id"] == order_id), None)
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Get artisan details
    artisan = next((a for a in MOCK_ARTISANS if a["name"] == order["artisan"]), None)
    
    # Generate detailed timeline
    timeline = generate_production_timeline(order["status"], order["progress"])
    
    return {
        "order_details": order,
        "artisan_info": artisan,
        "production_timeline": timeline,
        "customer_communication_log": [
            {"date": "2024-10-01T10:30:00", "type": "order_confirmation", "message": "Order confirmation sent"},
            {"date": "2024-10-02T09:15:00", "type": "production_update", "message": "Production started - pattern cutting"},
            {"date": "2024-10-04T14:20:00", "type": "progress_update", "message": "Stitching in progress"}
        ],
        "quality_checkpoints": [
            {"checkpoint": "Pattern Accuracy", "status": "passed", "inspector": "Quality Team A"},
            {"checkpoint": "Fabric Quality", "status": "passed", "inspector": "Quality Team A"},
            {"checkpoint": "Stitching Quality", "status": "in_progress", "inspector": "Quality Team B"}
        ]
    }

@app.put("/orders/{order_id}/status")
async def update_order_status(order_id: str, status_update: Dict[str, Any]):
    """Update order status and notify customer"""
    
    order_index = next((i for i, o in enumerate(MOCK_ORDERS) if o["order_id"] == order_id), None)
    
    if order_index is None:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Update order status
    MOCK_ORDERS[order_index]["status"] = status_update.get("status", MOCK_ORDERS[order_index]["status"])
    MOCK_ORDERS[order_index]["progress"] = status_update.get("progress", MOCK_ORDERS[order_index]["progress"])
    
    # Add status update log
    update_log = {
        "timestamp": datetime.now().isoformat(),
        "previous_status": MOCK_ORDERS[order_index]["status"],
        "new_status": status_update.get("status"),
        "updated_by": status_update.get("updated_by", "admin"),
        "notes": status_update.get("notes", "")
    }
    
    return {
        "message": "Order status updated successfully",
        "order_id": order_id,
        "update_log": update_log,
        "customer_notification": "SMS and email sent to customer"
    }

@app.get("/artisans")
async def get_all_artisans():
    """Get all artisans with their current workload and performance"""
    
    enriched_artisans = []
    
    for artisan in MOCK_ARTISANS:
        # Calculate workload percentage
        workload_percentage = (artisan["current_workload"] / artisan["capacity"]) * 100
        
        # Get active orders for this artisan
        active_orders = [o for o in MOCK_ORDERS if o["artisan"] == artisan["name"]]
        
        enriched_artisan = {
            **artisan,
            "workload_percentage": workload_percentage,
            "status": "overloaded" if workload_percentage > 90 else "busy" if workload_percentage > 70 else "available",
            "active_order_details": active_orders,
            "earnings_this_month": artisan["completed_this_month"] * 850,  # Average earnings per order
            "performance_trend": "improving" if artisan["rating"] > 4.5 else "stable"
        }
        
        enriched_artisans.append(enriched_artisan)
    
    return {
        "total_artisans": len(enriched_artisans),
        "artisans": enriched_artisans,
        "summary": {
            "available": len([a for a in enriched_artisans if a["status"] == "available"]),
            "busy": len([a for a in enriched_artisans if a["status"] == "busy"]),
            "overloaded": len([a for a in enriched_artisans if a["status"] == "overloaded"])
        },
        "performance_metrics": {
            "average_rating": sum(a["rating"] for a in MOCK_ARTISANS) / len(MOCK_ARTISANS),
            "total_capacity": sum(a["capacity"] for a in MOCK_ARTISANS),
            "total_workload": sum(a["current_workload"] for a in MOCK_ARTISANS),
            "capacity_utilization": (sum(a["current_workload"] for a in MOCK_ARTISANS) / sum(a["capacity"] for a in MOCK_ARTISANS)) * 100
        }
    }

@app.get("/artisans/{artisan_id}")
async def get_artisan_details(artisan_id: str):
    """Get detailed artisan profile and performance analytics"""
    
    artisan = next((a for a in MOCK_ARTISANS if a["artisan_id"] == artisan_id), None)
    
    if not artisan:
        raise HTTPException(status_code=404, detail="Artisan not found")
    
    # Get artisan's orders
    artisan_orders = [o for o in MOCK_ORDERS if o["artisan"] == artisan["name"]]
    
    return {
        "artisan_profile": artisan,
        "current_orders": artisan_orders,
        "performance_analytics": {
            "monthly_completion_rate": artisan["completed_this_month"],
            "average_order_time": "3.2 days",
            "quality_consistency": artisan["quality_score"],
            "customer_feedback_score": artisan["rating"],
            "earnings_this_month": artisan["completed_this_month"] * 850,
            "specialization_demand": "High" if len(artisan["specialization"]) > 1 else "Medium"
        },
        "capacity_management": {
            "current_workload": artisan["current_workload"],
            "maximum_capacity": artisan["capacity"],
            "recommended_new_orders": max(0, artisan["capacity"] - artisan["current_workload"]),
            "workload_trend": "stable"
        },
        "skill_development": {
            "suggested_training": ["Advanced embroidery techniques", "Premium fabric handling"],
            "certification_progress": "75% complete - Master Craftsman Level 2"
        }
    }

@app.post("/artisans/{artisan_id}/assign-order")
async def assign_order_to_artisan(artisan_id: str, order_assignment: Dict[str, Any]):
    """Assign an order to a specific artisan"""
    
    artisan = next((a for a in MOCK_ARTISANS if a["artisan_id"] == artisan_id), None)
    
    if not artisan:
        raise HTTPException(status_code=404, detail="Artisan not found")
    
    order_id = order_assignment.get("order_id")
    estimated_completion_time = order_assignment.get("estimated_completion_time", "3 days")
    
    # Check artisan capacity
    if artisan["current_workload"] >= artisan["capacity"]:
        return {
            "success": False,
            "message": "Artisan is at full capacity",
            "suggested_alternatives": [
                {"artisan_id": "ART003", "name": "Suresh Patel", "availability": "2 slots"},
                {"artisan_id": "ART004", "name": "Lakshmi Murthy", "availability": "1 slot"}
            ]
        }
    
    # Assign order
    return {
        "success": True,
        "message": f"Order {order_id} assigned to {artisan['name']}",
        "assignment_details": {
            "artisan_name": artisan["name"],
            "estimated_completion": estimated_completion_time,
            "artisan_notification": "SMS sent to artisan",
            "production_schedule_updated": True
        },
        "updated_workload": {
            "previous_workload": artisan["current_workload"],
            "new_workload": artisan["current_workload"] + 1,
            "capacity_remaining": artisan["capacity"] - artisan["current_workload"] - 1
        }
    }

@app.get("/analytics/business-insights")
async def get_business_insights():
    """Get comprehensive business analytics and insights"""
    
    # Calculate insights from mock data
    total_revenue = sum(o["total_amount"] for o in MOCK_ORDERS)
    avg_order_value = total_revenue / len(MOCK_ORDERS) if MOCK_ORDERS else 0
    
    # Product popularity analysis
    fabric_popularity = {}
    for order in MOCK_ORDERS:
        fabric = order["customization"]["fabric"]
        fabric_popularity[fabric] = fabric_popularity.get(fabric, 0) + 1
    
    return {
        "revenue_analytics": {
            "total_revenue": total_revenue,
            "average_order_value": avg_order_value,
            "revenue_growth": "+23.5% vs last month",
            "projected_monthly_revenue": 125000
        },
        "product_insights": {
            "most_popular_fabric": max(fabric_popularity.items(), key=lambda x: x[1])[0] if fabric_popularity else "Premium Cotton",
            "customization_rate": "78%",
            "average_customization_value": 249,
            "fabric_popularity": fabric_popularity
        },
        "customer_insights": {
            "new_customers_ratio": "34%",
            "repeat_customer_rate": "67%",
            "average_customer_lifetime_value": 3450,
            "customer_acquisition_cost": 245
        },
        "operational_insights": {
            "average_production_time": "5.2 days", 
            "quality_pass_rate": "96%",
            "on_time_delivery_rate": "94%",
            "artisan_efficiency_score": "87%"
        },
        "market_trends": {
            "growing_segments": ["Sustainable fabrics", "Monogramming", "Formal wear"],
            "declining_segments": ["Basic colors", "Standard fits"],
            "emerging_opportunities": ["Corporate bulk orders", "Wedding collections", "Regional expansion"]
        }
    }

@app.get("/quality-control/dashboard")
async def get_quality_control_dashboard():
    """Get quality control metrics and alerts"""
    
    return {
        "quality_overview": {
            "total_inspections_today": 12,
            "passed_inspections": 11,
            "failed_inspections": 1,
            "rework_required": 2,
            "quality_pass_rate": "96%"
        },
        "inspection_queue": [
            {"order_id": "SUT20241002", "inspection_type": "Final Quality Check", "priority": "high"},
            {"order_id": "SUT20241005", "inspection_type": "Fabric Quality", "priority": "medium"},
            {"order_id": "SUT20241007", "inspection_type": "Stitching Quality", "priority": "low"}
        ],
        "quality_alerts": [
            {
                "alert_type": "quality_issue",
                "order_id": "SUT20241001", 
                "issue": "Stitching alignment needs adjustment",
                "severity": "medium",
                "action_required": "Return to artisan for correction"
            }
        ],
        "quality_metrics": {
            "measurement_accuracy": "97.3%",
            "fabric_defect_rate": "1.2%",
            "stitching_quality_score": "94%", 
            "finishing_quality_score": "96%",
            "customer_satisfaction": "4.8/5"
        },
        "improvement_recommendations": [
            "Implement pre-production fabric inspection",
            "Enhanced training for Artisan ART003 on precision stitching",
            "Quality checkpoints after each major production step"
        ]
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=4006)
