"""
Sutraka Order Management System
Handles custom orders, production tracking, and artisan coordination
"""

import sqlite3
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from enum import Enum
import uuid

class OrderStatus(Enum):
    DRAFT = "draft"
    CONFIRMED = "confirmed"
    PATTERN_CUTTING = "pattern_cutting"
    STITCHING = "stitching"
    QUALITY_CHECK = "quality_check"
    FINISHING = "finishing"
    PACKAGING = "packaging"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class PaymentStatus(Enum):
    PENDING = "pending"
    PARTIAL = "partial"
    COMPLETED = "completed"
    REFUNDED = "refunded"

@dataclass
class CustomizationDetails:
    fabric_key: str
    color: str
    fit: str
    collar_style: Optional[str] = None
    cuff_style: Optional[str] = None
    monogram: Optional[str] = None
    monogram_position: Optional[str] = None
    contrast_details: List[str] = None
    special_instructions: Optional[str] = None

@dataclass
class ProductionStep:
    step_name: str
    status: str
    artisan_name: str
    artisan_id: str
    estimated_hours: float
    actual_hours: Optional[float] = None
    notes: Optional[str] = None
    photo_url: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

@dataclass
class Order:
    order_id: str
    user_id: int
    product_id: str
    base_price: int
    customization_cost: int
    total_amount: int
    customization_details: CustomizationDetails
    measurements: Dict[str, float]
    shipping_address: Dict
    status: OrderStatus
    payment_status: PaymentStatus
    production_steps: List[ProductionStep]
    estimated_delivery: datetime
    created_at: datetime
    updated_at: datetime

class OrderManager:
    def __init__(self, db_path: str = "orders.db"):
        self.db_path = db_path
        self._init_database()
        self.artisan_database = self._load_artisan_database()
    
    def _init_database(self):
        """Initialize order management database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Orders table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                product_id TEXT NOT NULL,
                base_price INTEGER NOT NULL,
                customization_cost INTEGER NOT NULL,
                total_amount INTEGER NOT NULL,
                customization_details TEXT NOT NULL,
                measurements TEXT NOT NULL,
                shipping_address TEXT NOT NULL,
                status TEXT NOT NULL,
                payment_status TEXT NOT NULL,
                estimated_delivery TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        ''')
        
        # Production steps table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS production_steps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id TEXT NOT NULL,
                step_name TEXT NOT NULL,
                status TEXT NOT NULL,
                artisan_name TEXT NOT NULL,
                artisan_id TEXT NOT NULL,
                estimated_hours REAL NOT NULL,
                actual_hours REAL,
                notes TEXT,
                photo_url TEXT,
                started_at TEXT,
                completed_at TEXT,
                FOREIGN KEY (order_id) REFERENCES orders (order_id)
            )
        ''')
        
        # Artisan tracking table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS artisan_work_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                artisan_id TEXT NOT NULL,
                order_id TEXT NOT NULL,
                step_name TEXT NOT NULL,
                work_date TEXT NOT NULL,
                hours_logged REAL NOT NULL,
                notes TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def _load_artisan_database(self) -> Dict:
        """Load artisan profiles and specializations"""
        return {
            "ART001": {
                "name": "Ramesh Kumar",
                "specialization": ["formal_shirts", "pattern_cutting"],
                "experience_years": 15,
                "location": "Coimbatore, Tamil Nadu",
                "rating": 4.8,
                "current_capacity": 3,
                "skills": ["precision_cutting", "hand_stitching", "quality_control"],
                "languages": ["Tamil", "Hindi", "English"],
                "story": "Master craftsman with heritage in traditional tailoring, now blending modern techniques with time-honored methods."
            },
            "ART002": {
                "name": "Priya Devi",
                "specialization": ["embroidery", "monogramming", "finishing"],
                "experience_years": 12,
                "location": "Lucknow, Uttar Pradesh",
                "rating": 4.9,
                "current_capacity": 5,
                "skills": ["chikankari", "machine_embroidery", "hand_embroidery"],
                "languages": ["Hindi", "Urdu", "English"],
                "story": "Third-generation embroidery artist, keeping alive the traditional Lucknowi chikankari while embracing contemporary designs."
            },
            "ART003": {
                "name": "Suresh Patel",
                "specialization": ["casual_wear", "finishing", "quality_check"],
                "experience_years": 10,
                "location": "Ahmedabad, Gujarat",
                "rating": 4.7,
                "current_capacity": 4,
                "skills": ["precision_stitching", "fabric_handling", "quality_assurance"],
                "languages": ["Gujarati", "Hindi", "English"],
                "story": "Innovative artisan combining traditional Gujarati craftsmanship with modern production techniques for contemporary casual wear."
            },
            "ART004": {
                "name": "Lakshmi Murthy",
                "specialization": ["silk_handling", "formal_wear", "premium_finishing"],
                "experience_years": 18,
                "location": "Bengaluru, Karnataka",
                "rating": 5.0,
                "current_capacity": 2,
                "skills": ["silk_expertise", "premium_stitching", "detail_work"],
                "languages": ["Kannada", "Tamil", "English"],
                "story": "Expert in handling premium fabrics, especially silk blends, with unmatched attention to detail and finishing quality."
            }
        }
    
    def create_order(self, 
                    user_id: int,
                    product_id: str,
                    base_price: int,
                    customization_details: CustomizationDetails,
                    measurements: Dict[str, float],
                    shipping_address: Dict) -> Order:
        """Create new custom order"""
        
        order_id = f"SUT{datetime.now().strftime('%Y%m%d')}{uuid.uuid4().hex[:8].upper()}"
        
        # Calculate customization cost
        customization_cost = self._calculate_customization_cost(customization_details)
        total_amount = base_price + customization_cost
        
        # Create production steps
        production_steps = self._create_production_plan(product_id, customization_details)
        
        # Calculate estimated delivery
        estimated_delivery = self._calculate_delivery_date(production_steps)
        
        order = Order(
            order_id=order_id,
            user_id=user_id,
            product_id=product_id,
            base_price=base_price,
            customization_cost=customization_cost,
            total_amount=total_amount,
            customization_details=customization_details,
            measurements=measurements,
            shipping_address=shipping_address,
            status=OrderStatus.DRAFT,
            payment_status=PaymentStatus.PENDING,
            production_steps=production_steps,
            estimated_delivery=estimated_delivery,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        # Save to database
        self._save_order(order)
        
        return order
    
    def _calculate_customization_cost(self, customization: CustomizationDetails) -> int:
        """Calculate additional cost for customizations"""
        cost = 0
        
        # Fabric premium (if applicable)
        fabric_premiums = {
            "premium_cotton": 0,
            "linen_blend": 200,
            "silk_cotton": 500,
            "khadi_cotton": 150,
            "oxford_cotton": 100
        }
        cost += fabric_premiums.get(customization.fabric_key, 0)
        
        # Collar customization
        if customization.collar_style:
            cost += 99
        
        # Cuff customization
        if customization.cuff_style:
            cost += 149
        
        # Monogramming
        if customization.monogram:
            cost += 199
        
        # Contrast details
        if customization.contrast_details:
            cost += len(customization.contrast_details) * 99
        
        return cost
    
    def _create_production_plan(self, product_id: str, customization: CustomizationDetails) -> List[ProductionStep]:
        """Create detailed production plan with artisan assignment"""
        
        steps = [
            ProductionStep(
                step_name="Pattern Cutting",
                status="pending",
                artisan_name=self.artisan_database["ART001"]["name"],
                artisan_id="ART001",
                estimated_hours=2.5
            ),
            ProductionStep(
                step_name="Initial Stitching",
                status="pending", 
                artisan_name=self.artisan_database["ART001"]["name"],
                artisan_id="ART001",
                estimated_hours=4.0
            )
        ]
        
        # Add monogramming step if required
        if customization.monogram:
            steps.append(ProductionStep(
                step_name="Monogramming",
                status="pending",
                artisan_name=self.artisan_database["ART002"]["name"],
                artisan_id="ART002",
                estimated_hours=1.5
            ))
        
        # Add finishing steps
        steps.extend([
            ProductionStep(
                step_name="Quality Check",
                status="pending",
                artisan_name=self.artisan_database["ART003"]["name"],
                artisan_id="ART003",
                estimated_hours=0.5
            ),
            ProductionStep(
                step_name="Final Finishing",
                status="pending",
                artisan_name=self.artisan_database["ART004"]["name"],
                artisan_id="ART004",
                estimated_hours=1.0
            ),
            ProductionStep(
                step_name="Packaging",
                status="pending",
                artisan_name="Packaging Team",
                artisan_id="PACK01",
                estimated_hours=0.5
            )
        ])
        
        return steps
    
    def _calculate_delivery_date(self, production_steps: List[ProductionStep]) -> datetime:
        """Calculate estimated delivery date based on production plan"""
        total_production_hours = sum(step.estimated_hours for step in production_steps)
        
        # Assume 8 working hours per day, 6 days per week
        working_days_needed = (total_production_hours / 8) * 1.5  # Add buffer
        
        # Add shipping time (2-3 days)
        total_days = int(working_days_needed) + 3
        
        return datetime.now() + timedelta(days=total_days)
    
    def _save_order(self, order: Order):
        """Save order to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Save main order
        cursor.execute('''
            INSERT INTO orders (
                order_id, user_id, product_id, base_price, customization_cost, 
                total_amount, customization_details, measurements, shipping_address,
                status, payment_status, estimated_delivery, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            order.order_id,
            order.user_id,
            order.product_id,
            order.base_price,
            order.customization_cost,
            order.total_amount,
            json.dumps(asdict(order.customization_details)),
            json.dumps(order.measurements),
            json.dumps(order.shipping_address),
            order.status.value,
            order.payment_status.value,
            order.estimated_delivery.isoformat(),
            order.created_at.isoformat(),
            order.updated_at.isoformat()
        ))
        
        # Save production steps
        for step in order.production_steps:
            cursor.execute('''
                INSERT INTO production_steps (
                    order_id, step_name, status, artisan_name, artisan_id,
                    estimated_hours, actual_hours, notes, photo_url, started_at, completed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                order.order_id,
                step.step_name,
                step.status,
                step.artisan_name,
                step.artisan_id,
                step.estimated_hours,
                step.actual_hours,
                step.notes,
                step.photo_url,
                step.started_at.isoformat() if step.started_at else None,
                step.completed_at.isoformat() if step.completed_at else None
            ))
        
        conn.commit()
        conn.close()
    
    def get_order(self, order_id: str) -> Optional[Order]:
        """Get order by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get main order
        cursor.execute('''
            SELECT * FROM orders WHERE order_id = ?
        ''', (order_id,))
        
        order_row = cursor.fetchone()
        if not order_row:
            conn.close()
            return None
        
        # Get production steps
        cursor.execute('''
            SELECT * FROM production_steps WHERE order_id = ? ORDER BY id
        ''', (order_id,))
        
        steps_rows = cursor.fetchall()
        conn.close()
        
        # Reconstruct order object
        production_steps = []
        for row in steps_rows:
            production_steps.append(ProductionStep(
                step_name=row[2],
                status=row[3],
                artisan_name=row[4],
                artisan_id=row[5],
                estimated_hours=row[6],
                actual_hours=row[7],
                notes=row[8],
                photo_url=row[9],
                started_at=datetime.fromisoformat(row[10]) if row[10] else None,
                completed_at=datetime.fromisoformat(row[11]) if row[11] else None
            ))
        
        customization_dict = json.loads(order_row[6])
        customization_details = CustomizationDetails(**customization_dict)
        
        order = Order(
            order_id=order_row[0],
            user_id=order_row[1],
            product_id=order_row[2],
            base_price=order_row[3],
            customization_cost=order_row[4],
            total_amount=order_row[5],
            customization_details=customization_details,
            measurements=json.loads(order_row[7]),
            shipping_address=json.loads(order_row[8]),
            status=OrderStatus(order_row[9]),
            payment_status=PaymentStatus(order_row[10]),
            production_steps=production_steps,
            estimated_delivery=datetime.fromisoformat(order_row[11]),
            created_at=datetime.fromisoformat(order_row[12]),
            updated_at=datetime.fromisoformat(order_row[13])
        )
        
        return order
    
    def update_production_step(self, order_id: str, step_name: str, 
                             status: str, notes: str = None, 
                             photo_url: str = None, hours_worked: float = None):
        """Update production step progress"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        update_fields = ["status = ?", "updated_at = ?"]
        update_values = [status, datetime.now().isoformat()]
        
        if status == "in_progress" and not self._step_started(order_id, step_name):
            update_fields.append("started_at = ?")
            update_values.append(datetime.now().isoformat())
        
        if status == "completed":
            update_fields.append("completed_at = ?")
            update_values.append(datetime.now().isoformat())
            
            if hours_worked:
                update_fields.append("actual_hours = ?")
                update_values.append(hours_worked)
        
        if notes:
            update_fields.append("notes = ?")
            update_values.append(notes)
        
        if photo_url:
            update_fields.append("photo_url = ?")
            update_values.append(photo_url)
        
        update_values.extend([order_id, step_name])
        
        cursor.execute(f'''
            UPDATE production_steps 
            SET {", ".join(update_fields)}
            WHERE order_id = ? AND step_name = ?
        ''', update_values)
        
        conn.commit()
        conn.close()
        
        # Check if order status needs updating
        self._update_order_status(order_id)
    
    def _step_started(self, order_id: str, step_name: str) -> bool:
        """Check if production step has been started"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT started_at FROM production_steps 
            WHERE order_id = ? AND step_name = ?
        ''', (order_id, step_name))
        
        result = cursor.fetchone()
        conn.close()
        
        return result and result[0] is not None
    
    def _update_order_status(self, order_id: str):
        """Update overall order status based on production progress"""
        order = self.get_order(order_id)
        if not order:
            return
        
        completed_steps = sum(1 for step in order.production_steps if step.status == "completed")
        total_steps = len(order.production_steps)
        
        if completed_steps == 0:
            new_status = OrderStatus.CONFIRMED
        elif completed_steps < total_steps:
            if any(step.step_name == "Pattern Cutting" and step.status == "completed" for step in order.production_steps):
                new_status = OrderStatus.STITCHING
            else:
                new_status = OrderStatus.PATTERN_CUTTING
        else:
            new_status = OrderStatus.DELIVERED
        
        # Update order status
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE orders SET status = ?, updated_at = ?
            WHERE order_id = ?
        ''', (new_status.value, datetime.now().isoformat(), order_id))
        
        conn.commit()
        conn.close()
    
    def get_artisan_workload(self, artisan_id: str) -> Dict:
        """Get current workload for an artisan"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get active orders for artisan
        cursor.execute('''
            SELECT DISTINCT p.order_id, o.status, p.step_name, p.status as step_status,
                   p.estimated_hours, p.actual_hours
            FROM production_steps p
            JOIN orders o ON p.order_id = o.order_id
            WHERE p.artisan_id = ? AND o.status NOT IN ('delivered', 'cancelled')
            ORDER BY o.created_at
        ''', (artisan_id,))
        
        active_orders = cursor.fetchall()
        
        # Calculate workload metrics
        pending_hours = sum(row[4] for row in active_orders if row[3] == "pending")
        in_progress_orders = len([row for row in active_orders if row[3] == "in_progress"])
        
        conn.close()
        
        artisan_info = self.artisan_database.get(artisan_id, {})
        
        return {
            "artisan_id": artisan_id,
            "artisan_name": artisan_info.get("name", "Unknown"),
            "location": artisan_info.get("location", "Unknown"),
            "experience_years": artisan_info.get("experience_years", 0),
            "rating": artisan_info.get("rating", 0),
            "current_workload": {
                "active_orders": len(active_orders),
                "in_progress_orders": in_progress_orders,
                "pending_hours": pending_hours,
                "capacity_utilization": min((pending_hours / (artisan_info.get("current_capacity", 1) * 40)) * 100, 100)
            },
            "recent_orders": [
                {
                    "order_id": row[0],
                    "step_name": row[2],
                    "step_status": row[3],
                    "estimated_hours": row[4]
                }
                for row in active_orders[:5]
            ]
        }
    
    def get_user_orders(self, user_id: int) -> List[Dict]:
        """Get all orders for a user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT order_id, product_id, total_amount, status, 
                   estimated_delivery, created_at
            FROM orders 
            WHERE user_id = ?
            ORDER BY created_at DESC
        ''', (user_id,))
        
        orders = []
        for row in cursor.fetchall():
            orders.append({
                "order_id": row[0],
                "product_id": row[1],
                "total_amount": row[2],
                "status": row[3],
                "estimated_delivery": row[4],
                "created_at": row[5]
            })
        
        conn.close()
        return orders

if __name__ == "__main__":
    # Test order manager
    manager = OrderManager()
    
    print("Order Manager initialized")
    print(f"Available artisans: {len(manager.artisan_database)}")
    
    # Example customization
    customization = CustomizationDetails(
        fabric_key="premium_cotton",
        color="blue",
        fit="slim_fit",
        collar_style="spread",
        cuff_style="barrel",
        monogram="NK",
        monogram_position="chest_pocket"
    )
    
    # Example measurements
    measurements = {
        "chest": 40,
        "waist": 34,
        "sleeve_length": 24.5,
        "height": 68
    }
    
    # Example address
    shipping_address = {
        "name": "Naman Khurana",
        "phone": "+91-9999999999",
        "address": "123 Sample Address",
        "city": "Delhi",
        "pincode": "110001"
    }
    
    # Create sample order
    order = manager.create_order(
        user_id=1,
        product_id="formal-shirt-001",
        base_price=899,
        customization_details=customization,
        measurements=measurements,
        shipping_address=shipping_address
    )
    
    print(f"\nOrder created: {order.order_id}")
    print(f"Total amount: ₹{order.total_amount}")
    print(f"Production steps: {len(order.production_steps)}")
    print(f"Estimated delivery: {order.estimated_delivery.strftime('%Y-%m-%d')}")
