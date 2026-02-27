from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List
import os
import shutil

from app.database import get_db, init_db
from app.models import User, Project, Interview, Insight, PRD
from app.auth import hash_password, verify_password, create_access_token, get_current_user
from app.transcription import transcribe
from app.nlp_engine import analyze, generate_prd
from app.utils import export_to_jira_json, export_to_pdf, save_to_file
from app.config import settings
from pydantic import BaseModel, EmailStr

# Initialize FastAPI
app = FastAPI(title="ProductFlow AI - Hackathon Edition")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For hackathon only
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads directory
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs("./exports", exist_ok=True)

# Initialize database
@app.on_event("startup")
def startup():
    init_db()
    print("✅ Database initialized")
    print(f"✅ Upload directory: {settings.UPLOAD_DIR}")

# ============================================================================
# SCHEMAS (Request/Response Models)
# ============================================================================

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    full_name: str = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class ProjectCreate(BaseModel):
    name: str
    description: str = None

class InterviewResponse(BaseModel):
    id: int
    filename: str
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class InsightResponse(BaseModel):
    id: int
    category: str
    theme: str
    quote: str
    priority: str
    sentiment: str
    
    class Config:
        from_attributes = True

# ============================================================================
# AUTHENTICATION ENDPOINTS
# ============================================================================

@app.post("/api/auth/register", response_model=TokenResponse)
def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """Register new user"""
    
    # Check if user exists
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(400, "Email already registered")
    
    # Create user
    user = User(
        email=user_data.email,
        hashed_password=hash_password(user_data.password),
        full_name=user_data.full_name
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Create token
    token = create_access_token({"sub": str(user.id), "email": user.email})
    
    return {"access_token": token}

@app.post("/api/auth/login", response_model=TokenResponse)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """Login user"""
    
    # Get user
    user = db.query(User).filter(User.email == credentials.email).first()
    if not user:
        raise HTTPException(401, "Invalid credentials")
    
    # Verify password
    if not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(401, "Invalid credentials")
    
    # Create token
    token = create_access_token({"sub": str(user.id), "email": user.email})
    
    return {"access_token": token}

@app.get("/api/auth/me")
def get_me(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get current user info"""
    user = db.query(User).filter(User.id == current_user["id"]).first()
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name
    }

# ============================================================================
# PROJECT ENDPOINTS
# ============================================================================

@app.post("/api/projects")
def create_project(
    project_data: ProjectCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create new project"""
    project = Project(
        user_id=current_user["id"],
        name=project_data.name,
        description=project_data.description
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    
    return {"id": project.id, "name": project.name}

@app.get("/api/projects")
def list_projects(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List user's projects"""
    projects = db.query(Project).filter(Project.user_id == current_user["id"]).all()
    
    return [{
        "id": p.id,
        "name": p.name,
        "description": p.description,
        "created_at": p.created_at,
        "interview_count": len(p.interviews)
    } for p in projects]

@app.get("/api/projects/{project_id}")
def get_project(
    project_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get project details"""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user["id"]
    ).first()
    
    if not project:
        raise HTTPException(404, "Project not found")
    
    return {
        "id": project.id,
        "name": project.name,
        "description": project.description,
        "created_at": project.created_at,
        "interviews": [{
            "id": i.id,
            "filename": i.filename,
            "status": i.status,
            "created_at": i.created_at
        } for i in project.interviews]
    }

# ============================================================================
# INTERVIEW UPLOAD & PROCESSING
# ============================================================================

@app.post("/api/projects/{project_id}/interviews")
async def upload_interview(
    project_id: int,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload interview file"""
    
    # Verify project ownership
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user["id"]
    ).first()
    
    if not project:
        raise HTTPException(404, "Project not found")
    
    # Validate file type
    allowed_types = ["audio/mpeg", "audio/wav", "audio/m4a", "video/mp4"]
    if file.content_type not in allowed_types:
        raise HTTPException(400, f"Unsupported file type: {file.content_type}")
    
    # Save file
    file_path = os.path.join(settings.UPLOAD_DIR, f"{project_id}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    file_size = os.path.getsize(file_path)
    
    # Create interview record
    interview = Interview(
        project_id=project_id,
        filename=file.filename,
        file_path=file_path,
        file_size=file_size,
        status="uploaded"
    )
    db.add(interview)
    db.commit()
    db.refresh(interview)
    
    # Process immediately (synchronous for hackathon simplicity)
    try:
        # 1. Transcribe
        interview.status = "processing"
        db.commit()
        
        transcript = transcribe(file_path)
        interview.transcript = transcript
        db.commit()
        
        # 2. Analyze
        analysis = analyze(transcript)
        
        # 3. Save insights
        for insight_data in analysis.insights:
            insight = Insight(
                interview_id=interview.id,
                category=insight_data.category,
                theme=insight_data.theme,
                quote=insight_data.quote,
                priority=insight_data.priority,
                sentiment=insight_data.sentiment
            )
            db.add(insight)
        db.commit()
        
        # 4. Generate PRD
        prd_content = generate_prd(
            analysis.insights,
            analysis.key_themes,
            analysis.summary
        )
        
        prd = PRD(
            interview_id=interview.id,
            title=f"{project.name} - PRD",
            content=prd_content,
            key_themes=analysis.key_themes
        )
        db.add(prd)
        
        # 5. Mark as completed
        interview.status = "completed"
        interview.processed_at = datetime.utcnow()
        db.commit()
        
        return {
            "interview_id": interview.id,
            "status": "completed",
            "insights_count": len(analysis.insights)
        }
        
    except Exception as e:
        interview.status = "failed"
        db.commit()
        raise HTTPException(500, f"Processing failed: {str(e)}")

# ============================================================================
# INTERVIEW DETAILS
# ============================================================================

@app.get("/api/interviews/{interview_id}")
def get_interview(
    interview_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get interview details"""
    
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(404, "Interview not found")
    
    # Verify ownership
    if interview.project.user_id != current_user["id"]:
        raise HTTPException(403, "Access denied")
    
    return {
        "id": interview.id,
        "filename": interview.filename,
        "status": interview.status,
        "transcript": interview.transcript,
        "created_at": interview.created_at,
        "insights": [{
            "id": i.id,
            "category": i.category,
            "theme": i.theme,
            "quote": i.quote,
            "priority": i.priority,
            "sentiment": i.sentiment
        } for i in interview.insights],
        "prd": {
            "id": interview.prd.id,
            "title": interview.prd.title,
            "content": interview.prd.content,
            "key_themes": interview.prd.key_themes
        } if interview.prd else None
    }

# ============================================================================
# EXPORT ENDPOINTS
# ============================================================================

@app.get("/api/prds/{prd_id}/export/jira")
def export_prd_to_jira(
    prd_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Export PRD to Jira JSON format"""
    
    prd = db.query(PRD).filter(PRD.id == prd_id).first()
    if not prd:
        raise HTTPException(404, "PRD not found")
    
    # Verify ownership
    if prd.interview.project.user_id != current_user["id"]:
        raise HTTPException(403, "Access denied")
    
    jira_json = export_to_jira_json(prd.content)
    
    # Save to file
    filename = f"jira_export_{prd_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    filepath = save_to_file(
        json.dumps(jira_json, indent=2),
        filename,
        "./exports"
    )
    
    return {
        "message": "Export successful",
        "download_url": f"/exports/{filename}",
        "data": jira_json
    }

@app.get("/api/prds/{prd_id}/export/pdf")
def export_prd_to_pdf(
    prd_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Export PRD to PDF"""
    
    prd = db.query(PRD).filter(PRD.id == prd_id).first()
    if not prd:
        raise HTTPException(404, "PRD not found")
    
    # Verify ownership
    if prd.interview.project.user_id != current_user["id"]:
        raise HTTPException(403, "Access denied")
    
    filename = f"prd_{prd_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join("./exports", filename)
    
    export_to_pdf(prd.content, filepath)
    
    return {
        "message": "PDF generated",
        "download_url": f"/exports/{filename}"
    }

@app.get("/api/prds/{prd_id}/export/markdown")
def export_prd_to_markdown(
    prd_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Export PRD as Markdown"""
    
    prd = db.query(PRD).filter(PRD.id == prd_id).first()
    if not prd:
        raise HTTPException(404, "PRD not found")
    
    # Verify ownership
    if prd.interview.project.user_id != current_user["id"]:
        raise HTTPException(403, "Access denied")
    
    filename = f"prd_{prd_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    filepath = save_to_file(prd.content, filename, "./exports")
    
    return {
        "message": "Markdown exported",
        "download_url": f"/exports/{filename}",
        "content": prd.content
    }

# Serve exports directory
app.mount("/exports", StaticFiles(directory="./exports"), name="exports")

# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.get("/health")
def health_check():
    return {"status": "healthy", "message": "ProductFlow AI Hackathon Edition"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)