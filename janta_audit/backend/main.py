from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional
import random
import string
from datetime import datetime, date
import math

from database import get_db
from models import Project, User, UserFeedback, PoliticalDonation, AIRedFlag, ProjectStatus, FeedbackRating
from schemas import (
    UserCreate, UserResponse, OTPRequest, OTPVerify, ProjectCreate, ProjectResponse, 
    ProjectUpdate, ProjectFilters, PoliticalDonationCreate, PoliticalDonationResponse,
    FeedbackCreate, FeedbackResponse, RedFlagResponse
)

app = FastAPI(
    title="Janata Audit API",
    description="AI-Powered Public Accountability Ecosystem",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory OTP storage (use Redis in production)
otp_storage = {}

def generate_otp():
    return ''.join(random.choices(string.digits, k=6))

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two points using Haversine formula"""
    R = 6371  # Earth's radius in kilometers
    
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat/2) * math.sin(dlat/2) + 
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * 
         math.sin(dlon/2) * math.sin(dlon/2))
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

def get_user_location(user_id: int, db: Session):
    """Get user location from database"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return None, None
    # For now, return None as we don't have latitude/longitude in User model
    # In production, you would add these fields to the User model
    return None, None

# User Authentication Endpoints
@app.post("/register", response_model=dict)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    """Register a new user with mobile OTP verification"""
    # Check if user already exists
    existing_user = db.query(User).filter(User.mobile_number == user.mobile_number).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")
    
    # Generate and store OTP
    otp = generate_otp()
    otp_storage[user.mobile_number] = {
        "otp": otp,
        "user_data": user,
        "created_at": datetime.now()
    }
    
    # In production, send OTP via SMS service
    print(f"OTP for {user.mobile_number}: {otp}")
    
    return {"message": "OTP sent to mobile number", "otp": otp}  # Remove otp in production

@app.post("/verify-otp", response_model=UserResponse)
def verify_otp(otp_data: OTPVerify, db: Session = Depends(get_db)):
    """Verify OTP and create user account"""
    if otp_data.mobile_number not in otp_storage:
        raise HTTPException(status_code=400, detail="OTP not found or expired")
    
    stored_data = otp_storage[otp_data.mobile_number]
    if stored_data["otp"] != otp_data.otp:
        raise HTTPException(status_code=400, detail="Invalid OTP")
    
    # Create user
    user_data = stored_data["user_data"]
    db_user = User(
        mobile_number=user_data.mobile_number,
        pincode=user_data.pincode,
        city=user_data.city,
        state=user_data.state,
        created_at=datetime.now(),
        is_verified="True"
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Clean up OTP storage
    del otp_storage[otp_data.mobile_number]
    
    return db_user

# Project Endpoints
@app.get("/projects", response_model=List[ProjectResponse])
def get_projects(
    state: Optional[str] = Query(None),
    city: Optional[str] = Query(None),
    pincode: Optional[str] = Query(None),
    department: Optional[str] = Query(None),
    status: Optional[ProjectStatus] = Query(None),
    min_budget: Optional[float] = Query(None),
    max_budget: Optional[float] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Get projects with filtering options"""
    query = db.query(Project)
    
    # Apply filters
    if state:
        query = query.filter(Project.state.ilike(f"%{state}%"))
    if city:
        query = query.filter(Project.city.ilike(f"%{city}%"))
    if pincode:
        query = query.filter(Project.pincode == pincode)
    if department:
        query = query.filter(Project.department.ilike(f"%{department}%"))
    if status:
        query = query.filter(Project.status == status)
    if min_budget:
        query = query.filter(Project.budget >= str(min_budget))
    if max_budget:
        query = query.filter(Project.budget <= str(max_budget))
    
    projects = query.offset(offset).limit(limit).all()
    return projects

@app.get("/projects/{project_id}", response_model=ProjectResponse)
def get_project(project_id: int, db: Session = Depends(get_db)):
    """Get a specific project by ID"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@app.post("/projects", response_model=ProjectResponse)
def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """Create a new project (for crowdsourcing)"""
    db_project = Project(**project.dict())
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

@app.put("/projects/{project_id}", response_model=ProjectResponse)
def update_project(project_id: int, project_update: ProjectUpdate, db: Session = Depends(get_db)):
    """Update a project"""
    db_project = db.query(Project).filter(Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    update_data = project_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_project, field, value)
    
    db.commit()
    db.refresh(db_project)
    return db_project

# Feedback Endpoints
@app.post("/feedback", response_model=FeedbackResponse)
def submit_feedback(feedback: FeedbackCreate, user_id: int, db: Session = Depends(get_db)):
    """Submit user feedback for a project"""
    # Verify user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Verify project exists
    project = db.query(Project).filter(Project.id == feedback.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Check if user is within reasonable distance (50km radius)
    # For now, skip distance check as we don't have user coordinates
    # In production, add latitude/longitude to User model and implement this check
    # if (project.latitude and project.longitude and 
    #     user.latitude and user.longitude):
    #     distance = calculate_distance(
    #         project.latitude, project.longitude,
    #         user.latitude, user.longitude
    #     )
    #     if distance > 50:  # 50km radius
    #         raise HTTPException(
    #             status_code=400, 
    #             detail="You must be within 50km of the project to submit feedback"
    #         )
    
    # Create feedback
    db_feedback = UserFeedback(
        comment=feedback.comment,
        photo_url=feedback.photo_url,
        rating=feedback.rating,
        project_id=feedback.project_id,
        user_id=user_id,
        timestamp=datetime.now()
    )
    
    db.add(db_feedback)
    db.commit()
    db.refresh(db_feedback)
    
    return db_feedback

@app.get("/projects/{project_id}/feedback", response_model=List[FeedbackResponse])
def get_project_feedback(project_id: int, db: Session = Depends(get_db)):
    """Get all feedback for a specific project"""
    feedbacks = db.query(UserFeedback).filter(UserFeedback.project_id == project_id).all()
    return feedbacks

# Political Donation Endpoints
@app.get("/donations/by_party/{party_name}", response_model=List[PoliticalDonationResponse])
def get_donations_by_party(party_name: str, db: Session = Depends(get_db)):
    """Get all donations for a specific political party"""
    donations = db.query(PoliticalDonation).filter(
        PoliticalDonation.political_party_name == party_name
    ).all()
    return donations

@app.post("/donations", response_model=PoliticalDonationResponse)
def create_donation(donation: PoliticalDonationCreate, db: Session = Depends(get_db)):
    """Create a new political donation record"""
    db_donation = PoliticalDonation(**donation.dict())
    db.add(db_donation)
    db.commit()
    db.refresh(db_donation)
    return db_donation

# AI Red Flags Endpoints
@app.get("/projects/{project_id}/red-flags", response_model=List[RedFlagResponse])
def get_project_red_flags(project_id: int, db: Session = Depends(get_db)):
    """Get AI red flags for a specific project"""
    red_flags = db.query(AIRedFlag).filter(AIRedFlag.project_id == project_id).all()
    return red_flags

@app.get("/red-flags", response_model=List[RedFlagResponse])
def get_all_red_flags(db: Session = Depends(get_db)):
    """Get all AI red flags"""
    red_flags = db.query(AIRedFlag).all()
    return red_flags

# Crowdsourcing Endpoints
@app.post("/projects/submit", response_model=ProjectResponse)
def submit_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """Submit a new project for crowdsourcing (pending approval)"""
    # Set status to pending approval
    project_data = project.dict()
    project_data["status"] = ProjectStatus.PENDING_APPROVAL
    
    db_project = Project(**project_data)
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "healthy", "message": "Janata Audit API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
