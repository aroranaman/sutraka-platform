"""
Sutraka User Management Service
Handles user profiles, measurements, and preferences
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict
import sqlite3
import hashlib
import jwt
import datetime
import uvicorn
from dataclasses import dataclass
import json

app = FastAPI(title="Sutraka User Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()
SECRET_KEY = "sutraka-secret-key-2024"

# Database setup
def init_db():
    conn = sqlite3.connect('sutraka_users.db')
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            name TEXT NOT NULL,
            phone TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # User measurements table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_measurements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            chest REAL,
            waist REAL,
            hips REAL,
            shoulder_width REAL,
            arm_length REAL,
            height REAL,
            recommended_size TEXT,
            confidence_score REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # User preferences table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_preferences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            preferred_fabrics TEXT,
            preferred_colors TEXT,
            preferred_fits TEXT,
            budget_min INTEGER,
            budget_max INTEGER,
            style_preferences TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Order history table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            order_data TEXT NOT NULL,
            total_amount INTEGER NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    conn.close()

# Initialize database
init_db()

# Pydantic models
class UserRegistration(BaseModel):
    name: str
    email: EmailStr
    password: str
    phone: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserMeasurements(BaseModel):
    chest: Optional[float] = None
    waist: Optional[float] = None
    hips: Optional[float] = None
    shoulder_width: Optional[float] = None
    arm_length: Optional[float] = None
    height: Optional[float] = None
    recommended_size: Optional[str] = None
    confidence_score: Optional[float] = None

class UserPreferences(BaseModel):
    preferred_fabrics: Optional[List[str]] = []
    preferred_colors: Optional[List[str]] = []
    preferred_fits: Optional[List[str]] = []
    budget_min: Optional[int] = None
    budget_max: Optional[int] = None
    style_preferences: Optional[List[str]] = []

class OrderCreate(BaseModel):
    items: List[Dict]
    total_amount: int
    shipping_address: Dict
    payment_method: str

# Utility functions
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password: str, password_hash: str) -> bool:
    return hash_password(password) == password_hash

def create_jwt_token(user_id: int, email: str) -> str:
    payload = {
        'user_id': user_id,
        'email': email,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm='HS256')

def verify_jwt_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    payload = verify_jwt_token(token)
    return payload

# API Endpoints
@app.get("/")
async def root():
    return {
        "message": "Sutraka User Service",
        "features": [
            "User registration and authentication",
            "Measurement storage and tracking",
            "Style preferences management",
            "Order history",
            "Personalized recommendations"
        ]
    }

@app.post("/auth/register")
async def register_user(user: UserRegistration):
    try:
        conn = sqlite3.connect('sutraka_users.db')
        cursor = conn.cursor()
        
        # Check if user already exists
        cursor.execute("SELECT id FROM users WHERE email = ?", (user.email,))
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="Email already registered")
        
        # Create new user
        password_hash = hash_password(user.password)
        cursor.execute(
            "INSERT INTO users (name, email, password_hash, phone) VALUES (?, ?, ?, ?)",
            (user.name, user.email, password_hash, user.phone)
        )
        
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Create JWT token
        token = create_jwt_token(user_id, user.email)
        
        return {
            "message": "User registered successfully",
            "user": {
                "id": user_id,
                "name": user.name,
                "email": user.email
            },
            "token": token
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")

@app.post("/auth/login")
async def login_user(user: UserLogin):
    try:
        conn = sqlite3.connect('sutraka_users.db')
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT id, name, email, password_hash FROM users WHERE email = ?",
            (user.email,)
        )
        
        user_data = cursor.fetchone()
        conn.close()
        
        if not user_data or not verify_password(user.password, user_data[3]):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Create JWT token
        token = create_jwt_token(user_data[0], user_data[2])
        
        return {
            "message": "Login successful",
            "user": {
                "id": user_data[0],
                "name": user_data[1],
                "email": user_data[2]
            },
            "token": token
        }
        
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=f"Login failed: {str(e)}")

@app.get("/profile")
async def get_user_profile(current_user: dict = Depends(get_current_user)):
    try:
        conn = sqlite3.connect('sutraka_users.db')
        cursor = conn.cursor()
        
        # Get user details
        cursor.execute(
            "SELECT id, name, email, phone FROM users WHERE id = ?",
            (current_user['user_id'],)
        )
        user_data = cursor.fetchone()
        
        # Get latest measurements
        cursor.execute(
            """SELECT chest, waist, hips, shoulder_width, arm_length, height, 
               recommended_size, confidence_score, created_at 
               FROM user_measurements 
               WHERE user_id = ? 
               ORDER BY created_at DESC LIMIT 1""",
            (current_user['user_id'],)
        )
        measurements_data = cursor.fetchone()
        
        # Get preferences
        cursor.execute(
            """SELECT preferred_fabrics, preferred_colors, preferred_fits, 
               budget_min, budget_max, style_preferences 
               FROM user_preferences 
               WHERE user_id = ?""",
            (current_user['user_id'],)
        )
        preferences_data = cursor.fetchone()
        
        conn.close()
        
        profile = {
            "user": {
                "id": user_data[0],
                "name": user_data[1],
                "email": user_data[2],
                "phone": user_data[3]
            } if user_data else None,
            "measurements": {
                "chest": measurements_data[0],
                "waist": measurements_data[1],
                "hips": measurements_data[2],
                "shoulder_width": measurements_data[3],
                "arm_length": measurements_data[4],
                "height": measurements_data[5],
                "recommended_size": measurements_data[6],
                "confidence_score": measurements_data[7],
                "measured_at": measurements_data[8]
            } if measurements_data else None,
            "preferences": {
                "preferred_fabrics": json.loads(preferences_data[0]) if preferences_data and preferences_data[0] else [],
                "preferred_colors": json.loads(preferences_data[1]) if preferences_data and preferences_data[1] else [],
                "preferred_fits": json.loads(preferences_data[2]) if preferences_data and preferences_data[2] else [],
                "budget_min": preferences_data[3] if preferences_data else None,
                "budget_max": preferences_data[4] if preferences_data else None,
                "style_preferences": json.loads(preferences_data[5]) if preferences_data and preferences_data[5] else []
            } if preferences_data else None
        }
        
        return profile
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Profile fetch failed: {str(e)}")

@app.post("/measurements")
async def save_measurements(
    measurements: UserMeasurements,
    current_user: dict = Depends(get_current_user)
):
    try:
        conn = sqlite3.connect('sutraka_users.db')
        cursor = conn.cursor()
        
        cursor.execute(
            """INSERT INTO user_measurements 
               (user_id, chest, waist, hips, shoulder_width, arm_length, height, 
                recommended_size, confidence_score) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                current_user['user_id'],
                measurements.chest,
                measurements.waist,
                measurements.hips,
                measurements.shoulder_width,
                measurements.arm_length,
                measurements.height,
                measurements.recommended_size,
                measurements.confidence_score
            )
        )
        
        measurement_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return {
            "message": "Measurements saved successfully",
            "measurement_id": measurement_id
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Measurements save failed: {str(e)}")

@app.post("/preferences")
async def save_preferences(
    preferences: UserPreferences,
    current_user: dict = Depends(get_current_user)
):
    try:
        conn = sqlite3.connect('sutraka_users.db')
        cursor = conn.cursor()
        
        # Check if preferences exist
        cursor.execute(
            "SELECT id FROM user_preferences WHERE user_id = ?",
            (current_user['user_id'],)
        )
        
        if cursor.fetchone():
            # Update existing preferences
            cursor.execute(
                """UPDATE user_preferences 
                   SET preferred_fabrics = ?, preferred_colors = ?, preferred_fits = ?,
                       budget_min = ?, budget_max = ?, style_preferences = ?,
                       updated_at = CURRENT_TIMESTAMP
                   WHERE user_id = ?""",
                (
                    json.dumps(preferences.preferred_fabrics),
                    json.dumps(preferences.preferred_colors),
                    json.dumps(preferences.preferred_fits),
                    preferences.budget_min,
                    preferences.budget_max,
                    json.dumps(preferences.style_preferences),
                    current_user['user_id']
                )
            )
        else:
            # Insert new preferences
            cursor.execute(
                """INSERT INTO user_preferences 
                   (user_id, preferred_fabrics, preferred_colors, preferred_fits,
                    budget_min, budget_max, style_preferences) 
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    current_user['user_id'],
                    json.dumps(preferences.preferred_fabrics),
                    json.dumps(preferences.preferred_colors),
                    json.dumps(preferences.preferred_fits),
                    preferences.budget_min,
                    preferences.budget_max,
                    json.dumps(preferences.style_preferences)
                )
            )
        
        conn.commit()
        conn.close()
        
        return {"message": "Preferences saved successfully"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Preferences save failed: {str(e)}")

@app.post("/orders")
async def create_order(
    order: OrderCreate,
    current_user: dict = Depends(get_current_user)
):
    try:
        conn = sqlite3.connect('sutraka_users.db')
        cursor = conn.cursor()
        
        order_data = {
            "items": order.items,
            "shipping_address": order.shipping_address,
            "payment_method": order.payment_method,
            "status": "pending"
        }
        
        cursor.execute(
            "INSERT INTO orders (user_id, order_data, total_amount) VALUES (?, ?, ?)",
            (current_user['user_id'], json.dumps(order_data), order.total_amount)
        )
        
        order_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return {
            "message": "Order created successfully",
            "order_id": order_id,
            "status": "pending"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Order creation failed: {str(e)}")

@app.get("/orders")
async def get_user_orders(current_user: dict = Depends(get_current_user)):
    try:
        conn = sqlite3.connect('sutraka_users.db')
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT id, order_data, total_amount, status, created_at FROM orders WHERE user_id = ? ORDER BY created_at DESC",
            (current_user['user_id'],)
        )
        
        orders = []
        for row in cursor.fetchall():
            order_data = json.loads(row[1])
            orders.append({
                "id": row[0],
                "items": order_data["items"],
                "total_amount": row[2],
                "status": row[3],
                "created_at": row[4],
                "shipping_address": order_data.get("shipping_address"),
                "payment_method": order_data.get("payment_method")
            })
        
        conn.close()
        
        return {"orders": orders}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Orders fetch failed: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=4002)
