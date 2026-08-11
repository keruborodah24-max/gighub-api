# main.py
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timedelta
from jose import jwt
import hashlib
import secrets

app = FastAPI(title="Product API", version="1.0.0")

# Mock database for testing
users_db = {}
products_db = {}
product_id_counter = 1

# Auth setup
SECRET_KEY = "test_secret_key_123456789012345678901234567890123"  # 32+ chars
ALGORITHM = "HS256"
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# Password hashing functions (simple version for testing)
def get_password_hash(password):
    salt = secrets.token_hex(16)
    return salt + ":" + hashlib.sha256((salt + password).encode()).hexdigest()

def verify_password(plain_password, hashed_password):
    if ":" not in hashed_password:
        return False
    salt, hash_value = hashed_password.split(":")
    return hash_value == hashlib.sha256((salt + plain_password).encode()).hexdigest()

# Models
class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    full_name: Optional[str] = None

class UserResponse(BaseModel):
    username: str
    email: str
    full_name: Optional[str] = None

class ProductCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    stock: int

class ProductResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    price: float
    stock: int

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    stock: Optional[int] = None

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=30)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username not in users_db:
            raise HTTPException(status_code=401, detail="Invalid token")
        return users_db[username]
    except:
        raise HTTPException(status_code=401, detail="Invalid token")

# Health check
@app.get("/health")
def health_check():
    return {"status": "healthy", "version": "1.0.0"}

# Authentication endpoints
@app.post("/register", status_code=201)
def register_user(user: UserCreate):
    if user.username in users_db:
        raise HTTPException(status_code=409, detail="Username already exists")
    
    if any(u["email"] == user.email for u in users_db.values()):
        raise HTTPException(status_code=409, detail="Email already exists")
    
    hashed_password = get_password_hash(user.password)
    users_db[user.username] = {
        "username": user.username,
        "email": user.email,
        "hashed_password": hashed_password,
        "full_name": user.full_name
    }
    
    return {"username": user.username, "email": user.email, "full_name": user.full_name}

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    if form_data.username not in users_db:
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    
    user = users_db[form_data.username]
    if not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    
    access_token = create_access_token(data={"sub": form_data.username})
    return {"access_token": access_token, "token_type": "bearer"}

# Product endpoints
@app.post("/products", status_code=201)
def create_product(product: ProductCreate, current_user = Depends(get_current_user)):
    global product_id_counter
    product_id = product_id_counter
    product_id_counter += 1
    
    products_db[product_id] = {
        "id": product_id,
        "name": product.name,
        "description": product.description,
        "price": product.price,
        "stock": product.stock
    }
    return products_db[product_id]

@app.get("/products")
def list_products():
    return list(products_db.values())

@app.get("/products/{product_id}")
def get_product(product_id: int):
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    return products_db[product_id]

@app.patch("/products/{product_id}")
def update_product(product_id: int, product_update: ProductUpdate):
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    
    product = products_db[product_id]
    update_data = product_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        product[key] = value
    
    return product

@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int):
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    
    del products_db[product_id]
    return None

# Users endpoint
@app.get("/users")
def list_users(current_user = Depends(get_current_user)):
    return [{"username": u["username"], "email": u["email"]} for u in users_db.values()]
 