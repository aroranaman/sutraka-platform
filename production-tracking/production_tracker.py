"""
Sutraka Production Tracking System
Real-time production monitoring with artisan updates and customer notifications
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import asyncio
import json
import uvicorn
from datetime import datetime, timedelta
import sqlite3
import logging
from enum import Enum

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Sutraka Production Tracking System",
    description="Real-time production monitoring with artisan coordination and customer updates",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ProductionStatus(Enum):
    CONFIRMED = "confirmed"
    PATTERN_CUTTING = "pattern_cutting"
    FABRIC_PREP = "fabric_preparation"
    STITCHING = "stitching"
    MONOGRAMMING = "monogramming"
    QUALITY_CHECK = "quality_check"
    FINISHING = "finishing"
    PACKAGING = "packaging"
    SHIPPED = "shipped"
    DELIVERED = "delivered"

class ProductionUpdate(BaseModel):
    order_id: str
    step_name: str
    status: ProductionStatus
    artisan_id: str
    notes: Optional[str] = None
    photo_url: Optional[str] = None
    hours_worked: Optional[float] = None

class ArtisanWorkLog(BaseModel):
    artisan_id: str
    order_id: str
    work_description: str
    hours_worked: float
    quality_notes: Optional[str] = None

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.order_subscribers: Dict[str, List[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, order_id: Optional[str] = None):
        await websocket.accept()
        self.active_connections.append(websocket)
        
        if order_id:
            if order_id not in self.order_subscribers:
                self.order_subscribers[order_id] = []
            self.order_subscribers[order_id].append(websocket)
    
    def disconnect(self, websocket: WebSocket, order_id: Optional[str] = None):
        self.active_connections.remove(websocket)
        
        if order_id and order_id in self.order_subscribers:
            if websocket in self.order_subscribers[order_id]:
                self.order_subscribers[order_id].remove(websocket)
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)
    
    async def broadcast_to_order(self, message: str, order_id: str):
        if order_id in self.order_subscribers:
            for connection in self.order_subscribers[order_id]:
                try:
                    await connection.send_text(message)
                except:
                    # Remove dead connections
                    self.order_subscribers[order_id].remove(connection)
    
    async def broadcast_all(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                # Remove dead connections
                self.active_connections.remove(connection)

manager = ConnectionManager()

# Database initialization
def init_production_db():
    """Initialize production tracking database"""
    conn = sqlite3.connect('production_tracking.db')
    cursor = conn.cursor()
    
    # Production timeline table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS production_timeline (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            step_name TEXT NOT NULL,
            status TEXT NOT NULL,
            artisan_id TEXT NOT NULL,
            estimated_hours REAL,
            actual_hours REAL,
            started_at TEXT,
            completed_at TEXT,
            notes TEXT,
            photo_url TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Artisan work log table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS artisan_work_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            artisan_id TEXT NOT NULL,
            work_date TEXT NOT NULL,
            work_description TEXT NOT NULL,
            hours_worked REAL NOT NULL,
            quality_notes TEXT,
            photo_evidence TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Customer notifications log
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customer_notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            notification_type TEXT NOT NULL,
            message TEXT NOT NULL,
            sent_at TEXT DEFAULT CURRENT_TIMESTAMP,
            delivery_status TEXT DEFAULT 'sent'
        )
    ''')
    
    # Production metrics table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS production_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            total_orders INTEGER,
            completed_orders INTEGER,
            average_production_time REAL,
            quality_pass_rate REAL,
            on_time_delivery_rate REAL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

# Initialize database
init_production_db()

# Sample production data
SAMPLE_PRODUCTION_DATA = {
    "SUT20241001": {
        "order_id": "SUT20241001",
        "product": "Premium Cotton Formal Shirt",
        "customer": "Naman Khurana",
        "artisan_assignments": {
            "pattern_cutting": "ART001",
            "stitching": "ART001", 
            "monogramming": "ART002",
            "quality_check": "ART003",
            "finishing": "ART004"
        },
        "timeline": [
            {
                "step": "Order Confirmed",
                "status": "completed",
                "artisan_id": "SYSTEM",
                "started_at": "2024-10-01T10:30:00",
                "completed_at": "2024-10-01T10:30:00",
                "notes": "Order confirmed and payment processed"
            },
            {
                "step": "Pattern Cutting",
                "status": "completed",
                "artisan_id": "ART001",
                "started_at": "2024-10-02T09:00:00",
                "completed_at": "2024-10-02T11:30:00",
                "actual_hours": 2.5,
                "notes": "Pattern cut with precision for size M",
                "photo_url": "/photos/SUT20241001_pattern.jpg"
            },
            {
                "step": "Stitching",
                "status": "in_progress",
                "artisan_id": "ART001",
                "started_at": "2024-10-03T10:00:00",
                "estimated_hours": 4.0,
                "notes": "Main body stitching 60% complete"
            }
        ],
        "estimated_completion": "2024-10-08T17:00:00",
        "actual_progress": 65
    }
}

@app.get("/")
async def root():
    return {
        "message": "Sutraka Production Tracking System",
        "features": [
            "Real-time production monitoring",
            "Artisan work logging",
            "Customer notification system",
            "Quality checkpoint tracking",
            "Production analytics",
            "WebSocket live updates"
        ],
        "tracked_orders": len(SAMPLE_PRODUCTION_DATA),
        "active_artisans": 4,
        "real_time_features": [
            "Live production updates",
            "Artisan progress logging", 
            "Customer notifications",
            "Quality alerts",
            "Production metrics"
        ]
    }

@app.get("/production/{order_id}")
async def get_production_status(order_id: str):
    """Get detailed production status for an order"""
    
    if order_id not in SAMPLE_PRODUCTION_DATA:
        raise HTTPException(status_code=404, detail="Order not found in production system")
    
    production_data = SAMPLE_PRODUCTION_DATA[order_id]
    
    # Calculate production metrics
    completed_steps = len([step for step in production_data["timeline"] if step["status"] == "completed"])
    total_steps = len(production_data["timeline"]) + 3  # Add remaining steps
    progress_percentage = (completed_steps / total_steps) * 100
    
    # Estimate remaining time
    remaining_steps = total_steps - completed_steps
    estimated_remaining_hours = remaining_steps * 2.5  # Average hours per step
    
    return {
        "order_id": order_id,
        "product_details": {
            "product": production_data["product"],
            "customer": production_data["customer"]
        },
        "production_progress": {
            "current_step": get_current_step(production_data["timeline"]),
            "progress_percentage": round(progress_percentage, 1),
            "completed_steps": completed_steps,
            "total_steps": total_steps,
            "estimated_completion": production_data["estimated_completion"]
        },
        "artisan_assignments": production_data["artisan_assignments"],
        "detailed_timeline": production_data["timeline"],
        "quality_checkpoints": generate_quality_checkpoints(production_data["timeline"]),
        "estimated_delivery": production_data["estimated_completion"],
        "production_metrics": {
            "total_hours_logged": sum(step.get("actual_hours", 0) for step in production_data["timeline"]),
            "estimated_total_hours": 12.0,
            "efficiency_score": "92%"
        }
    }

def get_current_step(timeline: List[Dict]) -> str:
    """Get the current production step"""
    for step in reversed(timeline):
        if step["status"] == "in_progress":
            return step["step"]
        elif step["status"] == "completed":
            continue
    
    # If no in-progress step, return next pending step
    completed_steps = {step["step"] for step in timeline if step["status"] == "completed"}
    
    all_steps = [
        "Order Confirmed", "Pattern Cutting", "Fabric Preparation", 
        "Stitching", "Monogramming", "Quality Check", "Finishing", "Packaging"
    ]
    
    for step in all_steps:
        if step not in completed_steps:
            return step
    
    return "Completed"

def generate_quality_checkpoints(timeline: List[Dict]) -> List[Dict]:
    """Generate quality checkpoints based on production timeline"""
    checkpoints = []
    
    for step in timeline:
        if step["status"] == "completed":
            checkpoints.append({
                "checkpoint": f"{step['step']} Quality",
                "status": "passed",
                "inspector": f"Quality Team {step['artisan_id'][-1]}",
                "checked_at": step["completed_at"],
                "notes": step.get("notes", "Quality standards met")
            })
    
    return checkpoints

@app.post("/production/{order_id}/update")
async def update_production_step(
    order_id: str,
    update: ProductionUpdate,
    background_tasks: BackgroundTasks
):
    """Update production step with real-time notifications"""
    
    if order_id not in SAMPLE_PRODUCTION_DATA:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Update production data
    timeline = SAMPLE_PRODUCTION_DATA[order_id]["timeline"]
    
    # Find and update the step
    step_updated = False
    for step in timeline:
        if step["step"] == update.step_name:
            step["status"] = update.status.value
            step["updated_at"] = datetime.now().isoformat()
            
            if update.notes:
                step["notes"] = update.notes
            if update.photo_url:
                step["photo_url"] = update.photo_url
            if update.hours_worked:
                step["actual_hours"] = update.hours_worked
            
            if update.status == ProductionStatus.STITCHING:
                step["started_at"] = datetime.now().isoformat()
            elif update.status in [ProductionStatus.QUALITY_CHECK, ProductionStatus.FINISHING]:
                step["completed_at"] = datetime.now().isoformat()
            
            step_updated = True
            break
    
    if not step_updated:
        # Add new step if not found
        new_step = {
            "step": update.step_name,
            "status": update.status.value,
            "artisan_id": update.artisan_id,
            "started_at": datetime.now().isoformat(),
            "notes": update.notes or "",
            "photo_url": update.photo_url or ""
        }
        
        if update.hours_worked:
            new_step["actual_hours"] = update.hours_worked
        
        timeline.append(new_step)
    
    # Calculate new progress
    completed_steps = len([s for s in timeline if s["status"] == "completed"])
    total_steps = 8  # Total production steps
    progress = (completed_steps / total_steps) * 100
    
    # Update overall progress
    SAMPLE_PRODUCTION_DATA[order_id]["actual_progress"] = progress
    
    # Create update message
    update_message = {
        "order_id": order_id,
        "step_name": update.step_name,
        "status": update.status.value,
        "progress": progress,
        "artisan_id": update.artisan_id,
        "timestamp": datetime.now().isoformat(),
        "message": f"Production update: {update.step_name} is now {update.status.value}"
    }
    
    # Send real-time update to subscribers
    await manager.broadcast_to_order(json.dumps(update_message), order_id)
    
    # Schedule customer notification
    background_tasks.add_task(
        send_customer_notification,
        order_id,
        update.step_name,
        update.status.value,
        progress
    )
    
    # Log artisan work
    background_tasks.add_task(
        log_artisan_work,
        update.artisan_id,
        order_id,
        update.step_name,
        update.hours_worked or 0,
        update.notes
    )
    
    return {
        "message": "Production step updated successfully",
        "order_id": order_id,
        "updated_step": update.step_name,
        "new_status": update.status.value,
        "progress": progress,
        "real_time_notification": "sent",
        "customer_notification": "scheduled"
    }

async def send_customer_notification(
    order_id: str,
    step_name: str,
    status: str,
    progress: float
):
    """Send customer notification about production progress"""
    
    try:
        # Create notification message based on step
        messages = {
            "pattern_cutting": "✂️ Great news! Pattern cutting for your custom piece has begun. Our skilled artisan is carefully cutting the fabric to your exact measurements.",
            "stitching": "🧵 Your garment is now being stitched! Our master craftsman is bringing your custom piece to life with precision and care.",
            "quality_check": "🔍 Quality check in progress! We're ensuring every detail meets our high standards before final finishing.",
            "finishing": "✨ Almost ready! Your custom piece is in final finishing stages. The attention to detail is looking amazing!",
            "packaging": "📦 Your custom piece is being carefully packaged and will be shipped soon!",
            "shipped": "🚚 Your order is on the way! Track your package for real-time delivery updates."
        }
        
        notification_message = messages.get(
            status,
            f"Production update: {step_name} is now {status}. Your order is {progress:.1f}% complete."
        )
        
        # Save notification to database
        conn = sqlite3.connect('production_tracking.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO customer_notifications (order_id, notification_type, message)
            VALUES (?, ?, ?)
        ''', (order_id, f"production_update_{status}", notification_message))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Customer notification sent for order {order_id}: {status}")
        
    except Exception as e:
        logger.error(f"Failed to send customer notification: {str(e)}")

async def log_artisan_work(
    artisan_id: str,
    order_id: str,
    work_description: str,
    hours_worked: float,
    notes: Optional[str] = None
):
    """Log artisan work hours and details"""
    
    try:
        conn = sqlite3.connect('production_tracking.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO artisan_work_log (
                order_id, artisan_id, work_date, work_description, 
                hours_worked, quality_notes
            ) VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            order_id,
            artisan_id,
            datetime.now().isoformat(),
            work_description,
            hours_worked,
            notes or ""
        ))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Work logged for artisan {artisan_id}: {hours_worked} hours on {work_description}")
        
    except Exception as e:
        logger.error(f"Failed to log artisan work: {str(e)}")

@app.post("/artisan/{artisan_id}/log-work")
async def log_artisan_work_entry(artisan_id: str, work_log: ArtisanWorkLog):
    """Allow artisan to log their work progress"""
    
    try:
        conn = sqlite3.connect('production_tracking.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO artisan_work_log (
                order_id, artisan_id, work_date, work_description,
                hours_worked, quality_notes
            ) VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            work_log.order_id,
            artisan_id,
            datetime.now().isoformat(),
            work_log.work_description,
            work_log.hours_worked,
            work_log.quality_notes or ""
        ))
        
        conn.commit()
        conn.close()
        
        # Broadcast work update to relevant subscribers
        work_update = {
            "type": "artisan_work_log",
            "artisan_id": artisan_id,
            "order_id": work_log.order_id,
            "work_description": work_log.work_description,
            "hours_worked": work_log.hours_worked,
            "timestamp": datetime.now().isoformat()
        }
        
        await manager.broadcast_to_order(json.dumps(work_update), work_log.order_id)
        
        return {
            "message": "Work logged successfully",
            "artisan_id": artisan_id,
            "order_id": work_log.order_id,
            "hours_logged": work_log.hours_worked,
            "total_hours_today": await get_artisan_daily_hours(artisan_id),
            "real_time_update": "sent"
        }
        
    except Exception as e:
        logger.error(f"Work logging failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

async def get_artisan_daily_hours(artisan_id: str) -> float:
    """Get total hours logged by artisan today"""
    
    try:
        conn = sqlite3.connect('production_tracking.db')
        cursor = conn.cursor()
        
        today = datetime.now().date().isoformat()
        cursor.execute('''
            SELECT SUM(hours_worked) FROM artisan_work_log
            WHERE artisan_id = ? AND DATE(work_date) = ?
        ''', (artisan_id, today))
        
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result[0] else 0.0
        
    except Exception as e:
        logger.error(f"Failed to get artisan daily hours: {str(e)}")
        return 0.0

@app.get("/analytics/production-metrics")
async def get_production_analytics():
    """Get comprehensive production analytics"""
    
    try:
        # Calculate metrics from sample data and database
        conn = sqlite3.connect('production_tracking.db')
        cursor = conn.cursor()
        
        # Get total work hours logged today
        today = datetime.now().date().isoformat()
        cursor.execute('''
            SELECT 
                COUNT(DISTINCT order_id) as orders_worked_on,
                SUM(hours_worked) as total_hours,
                COUNT(DISTINCT artisan_id) as active_artisans,
                AVG(hours_worked) as avg_hours_per_entry
            FROM artisan_work_log 
            WHERE DATE(work_date) = ?
        ''', (today,))
        
        daily_stats = cursor.fetchone()
        
        # Get artisan performance metrics
        cursor.execute('''
            SELECT 
                artisan_id,
                COUNT(*) as total_entries,
                SUM(hours_worked) as total_hours,
                AVG(hours_worked) as avg_hours_per_entry
            FROM artisan_work_log
            WHERE DATE(work_date) >= DATE('now', '-7 days')
            GROUP BY artisan_id
        ''')
        
        artisan_stats = cursor.fetchall()
        conn.close()
        
        return {
            "daily_production": {
                "orders_in_progress": daily_stats[0] if daily_stats[0] else 0,
                "total_hours_logged": daily_stats[1] if daily_stats[1] else 0,
                "active_artisans": daily_stats[2] if daily_stats[2] else 0,
                "average_productivity": f"{daily_stats[3]:.1f} hours/entry" if daily_stats[3] else "0 hours/entry"
            },
            "weekly_artisan_performance": [
                {
                    "artisan_id": stat[0],
                    "total_entries": stat[1],
                    "total_hours": stat[2],
                    "productivity_score": f"{stat[3]:.1f} hours/entry"
                }
                for stat in artisan_stats
            ] if artisan_stats else [],
            "production_efficiency": {
                "average_order_completion": "5.2 days",
                "quality_pass_rate": "96%",
                "on_time_delivery": "94%",
                "customer_satisfaction": "4.8/5"
            },
            "real_time_metrics": {
                "orders_being_worked_on_now": len(SAMPLE_PRODUCTION_DATA),
                "artisans_currently_active": 2,
                "quality_checks_pending": 1,
                "ready_to_ship": 0
            }
        }
        
    except Exception as e:
        logger.error(f"Production analytics failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/ws/{order_id}")
async def websocket_endpoint(websocket: WebSocket, order_id: str):
    """WebSocket endpoint for real-time production updates"""
    
    await manager.connect(websocket, order_id)
    
    try:
        # Send initial production status
        if order_id in SAMPLE_PRODUCTION_DATA:
            initial_data = {
                "type": "initial_status",
                "order_id": order_id,
                "production_data": SAMPLE_PRODUCTION_DATA[order_id],
                "connected_at": datetime.now().isoformat()
            }
            await manager.send_personal_message(json.dumps(initial_data), websocket)
        
        while True:
            # Keep connection alive
            data = await websocket.receive_text()
            
            # Handle any client messages (like heartbeat)
            if data == "ping":
                await manager.send_personal_message("pong", websocket)
                
    except WebSocketDisconnect:
        manager.disconnect(websocket, order_id)
        logger.info(f"Client disconnected from order {order_id} tracking")

@app.websocket("/ws/admin")
async def admin_websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for admin dashboard real-time updates"""
    
    await manager.connect(websocket)
    
    try:
        # Send initial admin dashboard data
        admin_data = {
            "type": "admin_dashboard",
            "total_orders": len(SAMPLE_PRODUCTION_DATA),
            "connected_at": datetime.now().isoformat(),
            "active_orders": list(SAMPLE_PRODUCTION_DATA.keys())
        }
        await manager.send_personal_message(json.dumps(admin_data), websocket)
        
        while True:
            data = await websocket.receive_text()
            
            if data == "ping":
                await manager.send_personal_message("pong", websocket)
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info("Admin client disconnected")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=4007)
