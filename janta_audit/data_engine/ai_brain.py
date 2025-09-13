import os
import google.generativeai as genai
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import datetime, timedelta
import re
from typing import List, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configure Google AI
genai.configure(api_key=os.getenv("GOOGLE_AI_API_KEY"))
model = genai.GenerativeModel('gemini-pro')

class AIAnomalyDetector:
    def __init__(self, db: Session):
        self.db = db
        self.model = model
    
    def find_suspicious_connections(self) -> List[Dict[str, Any]]:
        """
        Main function to detect suspicious connections and anomalies
        Returns list of detected anomalies
        """
        anomalies = []
        
        try:
            # Detect conflict of interest
            conflict_anomalies = self._detect_conflict_of_interest()
            anomalies.extend(conflict_anomalies)
            
            # Detect budget anomalies
            budget_anomalies = self._detect_budget_anomalies()
            anomalies.extend(budget_anomalies)
            
            # Detect negative sentiment patterns
            sentiment_anomalies = self._detect_negative_sentiment()
            anomalies.extend(sentiment_anomalies)
            
            # Save anomalies to database
            self._save_anomalies(anomalies)
            
        except Exception as e:
            logger.error(f"Error in find_suspicious_connections: {str(e)}")
        
        return anomalies
    
    def _detect_conflict_of_interest(self) -> List[Dict[str, Any]]:
        """Detect conflicts of interest between donors and contractors"""
        anomalies = []
        
        try:
            # Get all political donations
            donations = self.db.query(PoliticalDonation).all()
            
            for donation in donations:
                # Find projects where donor is also contractor
                projects = self.db.query(Project).filter(
                    Project.contractor_name.ilike(f"%{donation.donor_name}%")
                ).all()
                
                for project in projects:
                    # Check if the project is in the same state/region as the political party
                    if self._is_same_region(project, donation):
                        anomaly = {
                            "type": "Conflict of Interest",
                            "description": f"Potential conflict of interest: {donation.donor_name} donated {donation.amount} to {donation.political_party_name} and is also the contractor for project '{project.project_name}'",
                            "project_id": project.id,
                            "donation_id": donation.id,
                            "confidence_score": 0.8,
                            "details": {
                                "donor": donation.donor_name,
                                "party": donation.political_party_name,
                                "amount": donation.amount,
                                "project": project.project_name,
                                "contractor": project.contractor_name
                            }
                        }
                        anomalies.append(anomaly)
                        logger.info(f"Conflict of interest detected: {donation.donor_name}")
        
        except Exception as e:
            logger.error(f"Error in conflict detection: {str(e)}")
        
        return anomalies
    
    def _detect_budget_anomalies(self) -> List[Dict[str, Any]]:
        """Detect budget anomalies and overruns"""
        anomalies = []
        
        try:
            # Get projects with budget information
            projects = self.db.query(Project).filter(
                Project.budget.isnot(None),
                Project.budget != ""
            ).all()
            
            for project in projects:
                # Extract budget amount
                budget_amount = self._extract_budget_amount(project.budget)
                if budget_amount is None:
                    continue
                
                # Check for unusually high budgets (more than 1 crore)
                if budget_amount > 10000000:  # 1 crore
                    # Get feedback for this project
                    feedbacks = self.db.query(UserFeedback).filter(
                        UserFeedback.project_id == project.id
                    ).all()
                    
                    if feedbacks:
                        # Analyze sentiment of feedback
                        negative_count = sum(1 for f in feedbacks if f.rating == "Poor")
                        total_feedbacks = len(feedbacks)
                        
                        if total_feedbacks > 0 and (negative_count / total_feedbacks) > 0.7:
                            anomaly = {
                                "type": "Budget Anomaly",
                                "description": f"High budget project ({budget_amount:,}) with negative public sentiment ({negative_count}/{total_feedbacks} poor ratings)",
                                "project_id": project.id,
                                "confidence_score": 0.7,
                                "details": {
                                    "budget": budget_amount,
                                    "negative_feedback_ratio": negative_count / total_feedbacks,
                                    "total_feedbacks": total_feedbacks
                                }
                            }
                            anomalies.append(anomaly)
                            logger.info(f"Budget anomaly detected for project: {project.project_name}")
        
        except Exception as e:
            logger.error(f"Error in budget anomaly detection: {str(e)}")
        
        return anomalies
    
    def _detect_negative_sentiment(self) -> List[Dict[str, Any]]:
        """Detect negative sentiment patterns using AI"""
        anomalies = []
        
        try:
            # Get projects with recent feedback
            recent_date = datetime.now() - timedelta(days=30)
            feedbacks = self.db.query(UserFeedback).filter(
                UserFeedback.timestamp >= recent_date,
                UserFeedback.comment.isnot(None),
                UserFeedback.comment != ""
            ).all()
            
            # Group feedback by project
            project_feedbacks = {}
            for feedback in feedbacks:
                if feedback.project_id not in project_feedbacks:
                    project_feedbacks[feedback.project_id] = []
                project_feedbacks[feedback.project_id].append(feedback)
            
            for project_id, project_feedback_list in project_feedbacks.items():
                if len(project_feedback_list) < 3:  # Need minimum feedback for analysis
                    continue
                
                # Combine all comments for sentiment analysis
                all_comments = " ".join([f.comment for f in project_feedback_list if f.comment])
                
                # Use AI to analyze sentiment
                sentiment_score = self._analyze_sentiment_with_ai(all_comments)
                
                if sentiment_score < -0.5:  # Negative sentiment threshold
                    project = self.db.query(Project).filter(Project.id == project_id).first()
                    if project:
                        anomaly = {
                            "type": "Negative Public Sentiment",
                            "description": f"Project '{project.project_name}' shows strong negative public sentiment based on recent feedback",
                            "project_id": project_id,
                            "confidence_score": abs(sentiment_score),
                            "details": {
                                "sentiment_score": sentiment_score,
                                "feedback_count": len(project_feedback_list),
                                "sample_comments": all_comments[:200] + "..." if len(all_comments) > 200 else all_comments
                            }
                        }
                        anomalies.append(anomaly)
                        logger.info(f"Negative sentiment detected for project: {project.project_name}")
        
        except Exception as e:
            logger.error(f"Error in sentiment analysis: {str(e)}")
        
        return anomalies
    
    def _is_same_region(self, project: Project, donation: PoliticalDonation) -> bool:
        """Check if project and donation are in the same region"""
        # This is a simplified check - in reality, you'd need more sophisticated
        # geographic matching based on states, districts, etc.
        return True  # Placeholder - implement proper geographic matching
    
    def _extract_budget_amount(self, budget_str: str) -> float:
        """Extract numeric budget amount from budget string"""
        if not budget_str:
            return None
        
        # Remove common currency symbols and text
        cleaned = re.sub(r'[^\d.,]', '', budget_str)
        
        # Handle different formats (lakhs, crores, etc.)
        if 'lakh' in budget_str.lower():
            multiplier = 100000
        elif 'crore' in budget_str.lower():
            multiplier = 10000000
        else:
            multiplier = 1
        
        try:
            # Extract number
            numbers = re.findall(r'[\d,]+\.?\d*', cleaned)
            if numbers:
                # Take the largest number found
                max_number = max([float(n.replace(',', '')) for n in numbers])
                return max_number * multiplier
        except:
            pass
        
        return None
    
    def _analyze_sentiment_with_ai(self, text: str) -> float:
        """Analyze sentiment using Google AI"""
        try:
            prompt = f"""
            Analyze the sentiment of the following text about a government infrastructure project.
            Return only a number between -1 (very negative) and 1 (very positive).
            Text: {text}
            """
            
            response = self.model.generate_content(prompt)
            
            # Extract number from response
            import re
            numbers = re.findall(r'-?\d+\.?\d*', response.text)
            if numbers:
                return float(numbers[0])
            
        except Exception as e:
            logger.error(f"Error in AI sentiment analysis: {str(e)}")
        
        return 0.0  # Neutral if analysis fails
    
    def _save_anomalies(self, anomalies: List[Dict[str, Any]]):
        """Save detected anomalies to database"""
        try:
            from models import AIRedFlag, FlagType
            
            for anomaly in anomalies:
                # Check if anomaly already exists
                existing = self.db.query(AIRedFlag).filter(
                    AIRedFlag.project_id == anomaly.get("project_id"),
                    AIRedFlag.description == anomaly["description"]
                ).first()
                
                if not existing:
                    red_flag = AIRedFlag(
                        description=anomaly["description"],
                        flag_type=FlagType(anomaly["type"]),
                        project_id=anomaly.get("project_id"),
                        donation_id=anomaly.get("donation_id"),
                        created_at=datetime.now(),
                        confidence_score=anomaly.get("confidence_score", 0.0)
                    )
                    
                    self.db.add(red_flag)
            
            self.db.commit()
            logger.info(f"Saved {len(anomalies)} anomalies to database")
        
        except Exception as e:
            logger.error(f"Error saving anomalies: {str(e)}")
            self.db.rollback()

def run_ai_analysis(db: Session):
    """Run the complete AI analysis"""
    detector = AIAnomalyDetector(db)
    anomalies = detector.find_suspicious_connections()
    
    logger.info(f"AI analysis completed. Found {len(anomalies)} anomalies.")
    return anomalies

if __name__ == "__main__":
    from database import SessionLocal
    db = SessionLocal()
    try:
        run_ai_analysis(db)
    finally:
        db.close()
