from sqlalchemy import Column, Integer, String, Text, Float, Date, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from database import Base
import enum
from datetime import datetime

class ProjectStatus(enum.Enum):
    ONGOING = "Ongoing"
    COMPLETED = "Completed"
    TENDERED = "Tendered"
    PENDING_APPROVAL = "Pending Approval"

class FeedbackRating(enum.Enum):
    GOOD = "Good"
    AVERAGE = "Average"
    POOR = "Poor"

class FlagType(enum.Enum):
    CONFLICT_OF_INTEREST = "Conflict of Interest"
    BUDGET_ANOMALY = "Budget Anomaly"
    NEGATIVE_PUBLIC_SENTIMENT = "Negative Public Sentiment"

class Project(Base):
    __tablename__ = 'projects'

    id = Column(Integer, primary_key=True, index=True)
    project_name = Column(String(255), nullable=False)
    description = Column(Text)
    project_location = Column(String(255))
    latitude = Column(Float)
    longitude = Column(Float)
    budget = Column(String(100))
    status = Column(Enum(ProjectStatus), default=ProjectStatus.ONGOING)
    department = Column(String(255))
    start_date = Column(Date)
    end_date = Column(Date)
    source_url = Column(String(500))
    contractor_name = Column(String(255), nullable=True)
    state = Column(String(100))
    city = Column(String(100))
    pincode = Column(String(10))
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    # Relationships
    feedbacks = relationship("UserFeedback", back_populates="project")
    red_flags = relationship("AIRedFlag", back_populates="project")

class PoliticalDonation(Base):
    __tablename__ = 'political_donations'

    id = Column(Integer, primary_key=True, index=True)
    donor_name = Column(String(255), nullable=False)
    political_party_name = Column(String(255), nullable=False)
    amount = Column(Float, nullable=False)
    donation_date = Column(Date, nullable=False)
    source_url = Column(String(500))

    # Relationships
    red_flags = relationship("AIRedFlag", back_populates="donation")

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    mobile_number = Column(String(15), unique=True, nullable=False, index=True)
    pincode = Column(String(10), nullable=False)
    city = Column(String(100), nullable=False)
    state = Column(String(100), nullable=False)
    created_at = Column(DateTime, nullable=False)
    is_verified = Column(String(10), default="False")

    # Relationships
    feedbacks = relationship("UserFeedback", back_populates="user")

class UserFeedback(Base):
    __tablename__ = 'user_feedbacks'

    id = Column(Integer, primary_key=True, index=True)
    comment = Column(Text)
    photo_url = Column(String(500))
    rating = Column(Enum(FeedbackRating), nullable=False)
    timestamp = Column(DateTime, nullable=False)
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)

    # Relationships
    project = relationship("Project", back_populates="feedbacks")
    user = relationship("User", back_populates="feedbacks")

class AIRedFlag(Base):
    __tablename__ = 'ai_red_flags'

    id = Column(Integer, primary_key=True, index=True)
    description = Column(Text, nullable=False)
    flag_type = Column(Enum(FlagType), nullable=False)
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=True)
    donation_id = Column(Integer, ForeignKey('political_donations.id'), nullable=True)
    created_at = Column(DateTime, nullable=False)
    confidence_score = Column(Float, default=0.0)

    # Relationships
    project = relationship("Project", back_populates="red_flags")
    donation = relationship("PoliticalDonation", back_populates="red_flags")
