from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime
from enum import Enum

# Enums
class ProjectStatus(str, Enum):
    ONGOING = "Ongoing"
    COMPLETED = "Completed"
    TENDERED = "Tendered"
    PENDING_APPROVAL = "Pending Approval"

class FeedbackRating(str, Enum):
    GOOD = "Good"
    AVERAGE = "Average"
    POOR = "Poor"

class FlagType(str, Enum):
    CONFLICT_OF_INTEREST = "Conflict of Interest"
    BUDGET_ANOMALY = "Budget Anomaly"
    NEGATIVE_PUBLIC_SENTIMENT = "Negative Public Sentiment"

# User Schemas
class UserBase(BaseModel):
    mobile_number: str = Field(..., min_length=10, max_length=15)
    pincode: str = Field(..., min_length=6, max_length=10)
    city: str = Field(..., max_length=100)
    state: str = Field(..., max_length=100)

class UserCreate(UserBase):
    pass

class UserResponse(UserBase):
    id: int
    created_at: datetime
    is_verified: str

    class Config:
        from_attributes = True

# OTP Schemas
class OTPRequest(BaseModel):
    mobile_number: str = Field(..., min_length=10, max_length=15)

class OTPVerify(BaseModel):
    mobile_number: str = Field(..., min_length=10, max_length=15)
    otp: str = Field(..., min_length=6, max_length=6)

# Project Schemas
class ProjectBase(BaseModel):
    project_name: str = Field(..., max_length=255)
    description: Optional[str] = None
    project_location: Optional[str] = Field(None, max_length=255)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    budget: Optional[str] = Field(None, max_length=100)
    status: ProjectStatus = ProjectStatus.ONGOING
    department: Optional[str] = Field(None, max_length=255)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    source_url: Optional[str] = Field(None, max_length=500)
    contractor_name: Optional[str] = Field(None, max_length=255)

class ProjectCreate(ProjectBase):
    pass

class ProjectResponse(ProjectBase):
    id: int
    feedbacks: List['FeedbackResponse'] = []
    red_flags: List['RedFlagResponse'] = []

    class Config:
        from_attributes = True

class ProjectUpdate(BaseModel):
    project_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    project_location: Optional[str] = Field(None, max_length=255)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    budget: Optional[str] = Field(None, max_length=100)
    status: Optional[ProjectStatus] = None
    department: Optional[str] = Field(None, max_length=255)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    source_url: Optional[str] = Field(None, max_length=500)
    contractor_name: Optional[str] = Field(None, max_length=255)

# Political Donation Schemas
class PoliticalDonationBase(BaseModel):
    donor_name: str = Field(..., max_length=255)
    political_party_name: str = Field(..., max_length=255)
    amount: float = Field(..., gt=0)
    donation_date: date
    source_url: Optional[str] = Field(None, max_length=500)

class PoliticalDonationCreate(PoliticalDonationBase):
    pass

class PoliticalDonationResponse(PoliticalDonationBase):
    id: int

    class Config:
        from_attributes = True

# User Feedback Schemas
class FeedbackBase(BaseModel):
    comment: Optional[str] = None
    photo_url: Optional[str] = Field(None, max_length=500)
    rating: FeedbackRating
    project_id: int

class FeedbackCreate(FeedbackBase):
    pass

class FeedbackResponse(FeedbackBase):
    id: int
    timestamp: datetime
    user_id: int
    user: UserResponse

    class Config:
        from_attributes = True

# AI Red Flag Schemas
class RedFlagResponse(BaseModel):
    id: int
    description: str
    flag_type: FlagType
    created_at: datetime
    confidence_score: float
    project_id: Optional[int] = None
    donation_id: Optional[int] = None

    class Config:
        from_attributes = True

# Query Parameters
class ProjectFilters(BaseModel):
    state: Optional[str] = None
    city: Optional[str] = None
    pincode: Optional[str] = None
    department: Optional[str] = None
    status: Optional[ProjectStatus] = None
    min_budget: Optional[float] = None
    max_budget: Optional[float] = None
    limit: int = Field(default=50, le=100)
    offset: int = Field(default=0, ge=0)

# Update forward references
ProjectResponse.model_rebuild()
FeedbackResponse.model_rebuild()
