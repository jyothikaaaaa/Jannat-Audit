#!/usr/bin/env python3
"""
Janata Audit - Data Extraction Runner
This script runs all scrapers and populates the database with government project data.
"""

import os
import sys
import logging
from datetime import datetime
from sqlalchemy.orm import Session

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from database import SessionLocal, engine
from models import Base
from scraper_manager import ScraperManager
from ai_brain import run_ai_analysis

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data_extraction.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def create_tables():
    """Create all database tables"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Error creating tables: {str(e)}")
        raise

def run_data_extraction():
    """Run the complete data extraction process"""
    logger.info("Starting Janata Audit data extraction process...")
    
    # Create database tables
    create_tables()
    
    # Initialize database session
    db = SessionLocal()
    
    try:
        # Step 1: Run all scrapers
        logger.info("Step 1: Running data scrapers...")
        scraper_manager = ScraperManager(db)
        scraping_results = scraper_manager.run_all_scrapers()
        
        logger.info(f"Scraping completed. Results: {scraping_results}")
        
        # Step 2: Run AI analysis
        logger.info("Step 2: Running AI analysis...")
        ai_results = run_ai_analysis(db)
        
        logger.info(f"AI analysis completed. Found {len(ai_results)} anomalies.")
        
        # Step 3: Generate summary report
        logger.info("Step 3: Generating summary report...")
        generate_summary_report(db, scraping_results, ai_results)
        
        logger.info("Data extraction process completed successfully!")
        
    except Exception as e:
        logger.error(f"Error during data extraction: {str(e)}")
        raise
    finally:
        db.close()

def generate_summary_report(db: Session, scraping_results: dict, ai_results: list):
    """Generate a summary report of the data extraction process"""
    try:
        from models import Project, PoliticalDonation, AIRedFlag, UserFeedback
        
        # Get counts
        total_projects = db.query(Project).count()
        total_donations = db.query(PoliticalDonation).count()
        total_red_flags = db.query(AIRedFlag).count()
        total_feedbacks = db.query(UserFeedback).count()
        
        # Generate report
        report = f"""
        ========================================
        JANATA AUDIT - DATA EXTRACTION REPORT
        ========================================
        Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        
        SCRAPING RESULTS:
        {scraping_results}
        
        DATABASE STATISTICS:
        - Total Projects: {total_projects}
        - Total Political Donations: {total_donations}
        - Total AI Red Flags: {total_red_flags}
        - Total User Feedbacks: {total_feedbacks}
        
        AI ANALYSIS:
        - Anomalies Detected: {len(ai_results)}
        
        ========================================
        """
        
        # Save report to file
        with open('extraction_report.txt', 'w') as f:
            f.write(report)
        
        logger.info("Summary report generated successfully")
        print(report)
        
    except Exception as e:
        logger.error(f"Error generating summary report: {str(e)}")

def main():
    """Main function"""
    try:
        run_data_extraction()
    except KeyboardInterrupt:
        logger.info("Data extraction interrupted by user")
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
