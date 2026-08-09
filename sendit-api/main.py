from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, status, Request, Form
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select
from datetime import datetime
import os
import shutil
import aiofiles
import json
from typing import Optional

from database.session import create_db_and_tables, get_session
from models.user import User, UserCreate, UserResponse
from models.document import Document, DocumentCreate, DocumentUpdate
from auth import (
    hash_password, verify_password, create_access_token,
    get_current_user, get_current_admin, get_current_manager
)
from services.weather import get_weather

# ============================================================
# CREATE FASTAPI APP FIRST - THIS MUST COME BEFORE @app DECORATORS
# ============================================================
app = FastAPI(title="SendIt API", version="1.0.0")

# ============================================================
# CONFIGURATION
# ============================================================
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

MAX_FILE_SIZE = int(os.getenv("MAX_UPLOAD_SIZE", 5 * 1024 * 1024))  # 5 MB
ALLOWED_EXTENSIONS = [".pdf", ".jpg", ".jpeg", ".png", ".docx"]

# ============================================================
# STARTUP EVENTS
# ============================================================
@app.on_event("startup")
def on_startup():
    create_db_and_tables()

# ============================================================
# AUTHENTICATION ENDPOINTS
# ============================================================
@app.post("/register", response_model=UserResponse, status_code=201)
def register(user_data: UserCreate, session: Session = Depends(get_session)):
    """Register a new user."""
    existing_user = session.exec(select(User).where(User.username == user_data.username)).first()
    if existing_user:
        raise HTTPException(400, "Username already exists")
    
    existing_email = session.exec(select(User).where(User.email == user_data.email)).first()
    if existing_email:
        raise HTTPException(400, "Email already exists")
    
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hash_password(user_data.password),
        full_name=user_data.full_name,
        role=user_data.role
    )
    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    
    return new_user

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    """Login and get access token."""
    user = session.exec(select(User).where(User.username == form_data.username)).first()
    
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(401, "Invalid username or password")
    
    if not user.is_active:
        raise HTTPException(403, "User account is inactive")
    
    user.last_login = datetime.utcnow()
    session.commit()
    
    access_token = create_access_token(data={"sub": user.username})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role
        }
    }

# ============================================================
# FILE UPLOAD ENDPOINTS
# ============================================================
@app.post("/documents/upload", status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    city: str = Form(...),
    description: Optional[str] = Form(None),
    country: str = Form("Kenya"),
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Upload a document with validation and weather enrichment."""
    file_extension = os.path.splitext(file.filename)[1].lower()
    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"File type not allowed. Allowed: {', '.join(ALLOWED_EXTENSIONS)}")
    
    contents = await file.read()
    file_size = len(contents)
    if file_size > MAX_FILE_SIZE:
        raise HTTPException(400, f"File too large. Max size: {MAX_FILE_SIZE // (1024*1024)} MB")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_filename = f"{timestamp}_{current_user.id}_{file.filename.replace(' ', '_')}"
    file_path = os.path.join(UPLOAD_DIR, safe_filename)
    
    async with aiofiles.open(file_path, 'wb') as out_file:
        await out_file.write(contents)
    
    document = Document(
        filename=safe_filename,
        original_filename=file.filename,
        file_size=file_size,
        file_type=file.content_type or "application/octet-stream",
        city=city,
        country=country,
        description=description,
        uploader_id=current_user.id,
        file_path=file_path,
        status="processing"
    )
    session.add(document)
    session.commit()
    session.refresh(document)
    
    try:
        weather_data = await get_weather(city, country)
        if weather_data and "error" not in weather_data:
            document.weather_data = json.dumps(weather_data)
            document.weather_fetched_at = datetime.utcnow()
            document.status = "enriched"
            session.commit()
        else:
            document.status = "uploaded"
            session.commit()
    except Exception as e:
        print(f"Weather API error: {e}")
        document.status = "uploaded"
        session.commit()
    
    return {
        "message": "Document uploaded successfully",
        "document_id": document.id,
        "filename": document.original_filename,
        "status": document.status
    }

@app.get("/documents")
def list_documents(
    status: Optional[str] = None,
    city: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """List all documents with optional filters."""
    query = select(Document)
    
    if current_user.role not in ["admin", "manager"]:
        query = query.where(Document.uploader_id == current_user.id)
    
    if status:
        query = query.where(Document.status == status)
    if city:
        query = query.where(Document.city == city)
    
    documents = session.exec(query).all()
    return documents

# ============================================================
# SEARCH ENDPOINT - MUST COME BEFORE /documents/{document_id}
# ============================================================
@app.get("/documents/search")
def search_documents(
    q: Optional[str] = None,
    city: Optional[str] = None,
    status: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Search documents with multiple filters."""
    query = select(Document)
    
    if current_user.role not in ["admin", "manager"]:
        query = query.where(Document.uploader_id == current_user.id)
    
    if q:
        query = query.where(
            (Document.filename.contains(q)) |
            (Document.original_filename.contains(q)) |
            (Document.city.contains(q)) |
            (Document.country.contains(q)) |
            (Document.description.contains(q))
        )
    
    if city:
        query = query.where(Document.city == city)
    
    if status:
        query = query.where(Document.status == status)
    
    if date_from:
        query = query.where(Document.uploaded_at >= date_from)
    
    if date_to:
        query = query.where(Document.uploaded_at <= date_to)
    
    results = session.exec(query).all()
    
    return {
        "total": len(results),
        "results": results
    }

# ============================================================
# SINGLE DOCUMENT OPERATIONS (AFTER /documents/search)
# ============================================================
@app.get("/documents/{document_id}")
def get_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Get a specific document."""
    document = session.get(Document, document_id)
    if not document:
        raise HTTPException(404, "Document not found")
    
    if current_user.role not in ["admin", "manager"] and document.uploader_id != current_user.id:
        raise HTTPException(403, "Access denied")
    
    return document

@app.delete("/documents/{document_id}")
def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_manager),
    session: Session = Depends(get_session)
):
    """Delete a document (managers and admins only)."""
    document = session.get(Document, document_id)
    if not document:
        raise HTTPException(404, "Document not found")
    
    if os.path.exists(document.file_path):
        os.remove(document.file_path)
    
    session.delete(document)
    session.commit()
    
    return {"message": "Document deleted successfully"}

@app.put("/documents/{document_id}")
def update_document(
    document_id: int,
    document_update: DocumentUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Update document metadata."""
    document = session.get(Document, document_id)
    if not document:
        raise HTTPException(404, "Document not found")
    
    if current_user.role not in ["admin", "manager"] and document.uploader_id != current_user.id:
        raise HTTPException(403, "Access denied")
    
    update_data = document_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(document, key, value)
    
    document.updated_at = datetime.utcnow()
    session.commit()
    session.refresh(document)
    
    return document

# ============================================================
# DOCUMENT ENRICHMENT ENDPOINTS
# ============================================================
@app.post("/documents/{document_id}/enrich")
async def enrich_document(
    document_id: int,
    current_user: User = Depends(get_current_manager),
    session: Session = Depends(get_session)
):
    """Manually trigger weather enrichment for a document."""
    document = session.get(Document, document_id)
    if not document:
        raise HTTPException(404, "Document not found")
    
    if document.status == "enriched":
        return {"message": "Document already enriched"}
    
    weather_data = await get_weather(document.city, document.country)
    if weather_data and "error" not in weather_data:
        document.weather_data = json.dumps(weather_data)
        document.weather_fetched_at = datetime.utcnow()
        document.status = "enriched"
        session.commit()
        return {
            "message": "Document enriched successfully",
            "weather": weather_data
        }
    else:
        document.status = "failed"
        session.commit()
        raise HTTPException(500, "Failed to enrich document with weather data")

@app.get("/documents/{document_id}/weather")
def get_document_weather(
    document_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Get the weather data associated with a document."""
    document = session.get(Document, document_id)
    if not document:
        raise HTTPException(404, "Document not found")
    
    if current_user.role not in ["admin", "manager"] and document.uploader_id != current_user.id:
        raise HTTPException(403, "Access denied")
    
    if not document.weather_data:
        raise HTTPException(404, "No weather data available for this document")
    
    return {
        "document_id": document.id,
        "city": document.city,
        "country": document.country,
        "weather": json.loads(document.weather_data)
    }

# ============================================================
# VERSIONED UPLOAD (EXERCISE 2)
# ============================================================
@app.post("/documents/upload-versioned", status_code=201)
async def upload_versioned_document(
    file: UploadFile = File(...),
    city: str = Form(...),
    description: Optional[str] = Form(None),
    country: str = Form("Kenya"),
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Upload a document with versioning."""
    file_extension = os.path.splitext(file.filename)[1].lower()
    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"File type not allowed. Allowed: {', '.join(ALLOWED_EXTENSIONS)}")
    
    contents = await file.read()
    file_size = len(contents)
    if file_size > MAX_FILE_SIZE:
        raise HTTPException(400, f"File too large. Max size: {MAX_FILE_SIZE // (1024*1024)} MB")
    
    existing = session.exec(
        select(Document).where(
            Document.original_filename == file.filename,
            Document.uploader_id == current_user.id
        )
    ).first()
    
    version = 2 if existing else 1
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_filename = f"{timestamp}_{current_user.id}_v{version}_{file.filename.replace(' ', '_')}"
    file_path = os.path.join(UPLOAD_DIR, safe_filename)
    
    async with aiofiles.open(file_path, 'wb') as out_file:
        await out_file.write(contents)
    
    document = Document(
        filename=safe_filename,
        original_filename=file.filename,
        file_size=file_size,
        file_type=file.content_type or "application/octet-stream",
        city=city,
        country=country,
        description=description,
        uploader_id=current_user.id,
        file_path=file_path,
        status="processing"
    )
    
    session.add(document)
    session.commit()
    session.refresh(document)
    
    try:
        weather_data = await get_weather(city, country)
        if weather_data and "error" not in weather_data:
            document.weather_data = json.dumps(weather_data)
            document.weather_fetched_at = datetime.utcnow()
            document.status = "enriched"
            session.commit()
    except Exception as e:
        print(f"Weather API error: {e}")
        document.status = "uploaded"
        session.commit()
    
    return {
        "message": "Document uploaded successfully",
        "document_id": document.id,
        "version": version,
        "filename": document.original_filename,
        "status": document.status
    }

# ============================================================
# WEBHOOKS (EXERCISE 3)
# ============================================================
webhooks = []

@app.post("/webhooks/register")
def register_webhook(
    webhook_url: str,
    event_type: str,
    current_user: User = Depends(get_current_admin),
    session: Session = Depends(get_session)
):
    """Register a webhook for document events."""
    if event_type not in ["document.enriched", "document.uploaded", "document.failed"]:
        raise HTTPException(400, "Invalid event type")
    
    webhook = {
        "id": len(webhooks) + 1,
        "url": webhook_url,
        "event_type": event_type,
        "created_at": datetime.utcnow(),
        "created_by": current_user.id
    }
    webhooks.append(webhook)
    
    return {
        "message": "Webhook registered successfully",
        "webhook": webhook
    }

@app.get("/webhooks")
def list_webhooks(
    current_user: User = Depends(get_current_admin),
    session: Session = Depends(get_session)
):
    """List all registered webhooks."""
    return webhooks

# ============================================================
# HEALTH CHECK
# ============================================================
@app.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

# ============================================================
# RUN THE APP
# ============================================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
