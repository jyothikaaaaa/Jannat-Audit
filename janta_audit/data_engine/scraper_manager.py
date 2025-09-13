import logging
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime
import time

from scrapers.eci_scraper import ECIScraper
from scrapers.karnataka_scraper import KarnatakaScraper
from scrapers.central_procurement_scraper import CentralProcurementScraper
from scrapers.nhai_scraper import NHAIScraper
from scrapers.smart_cities_scraper import SmartCitiesScraper
from models import Project, PoliticalDonation, ProjectStatus

logger = logging.getLogger(__name__)

class ScraperManager:
    """Manages all scrapers and coordinates data collection"""
    
    def __init__(self, db: Session):
        self.db = db
        self.scrapers = {
            'eci': ECIScraper(),
            'karnataka': KarnatakaScraper(),
            'central_procurement': CentralProcurementScraper(),
            'nhai': NHAIScraper(),
            'smart_cities': SmartCitiesScraper(),
        }
    
    def run_all_scrapers(self) -> Dict[str, int]:
        """Run all scrapers and return counts of scraped items"""
        results = {}
        
        for name, scraper in self.scrapers.items():
            try:
                logger.info(f"Starting scraper: {name}")
                
                # Scrape projects
                projects = scraper.scrape_projects()
                project_count = self._save_projects(projects)
                results[f"{name}_projects"] = project_count
                
                # Scrape donations
                donations = scraper.scrape_donations()
                donation_count = self._save_donations(donations)
                results[f"{name}_donations"] = donation_count
                
                logger.info(f"Scraper {name} completed: {project_count} projects, {donation_count} donations")
                
                # Add delay between scrapers to be respectful
                time.sleep(5)
                
            except Exception as e:
                logger.error(f"Error running scraper {name}: {str(e)}")
                results[f"{name}_error"] = str(e)
        
        return results
    
    def _save_projects(self, projects: List[Dict[str, Any]]) -> int:
        """Save scraped projects to database"""
        saved_count = 0
        
        for project_data in projects:
            try:
                # Check if project already exists
                existing = self.db.query(Project).filter(
                    Project.project_name == project_data.get("project_name"),
                    Project.source_url == project_data.get("source_url")
                ).first()
                
                if existing:
                    continue
                
                # Create new project
                project = Project(
                    project_name=project_data.get("project_name", ""),
                    description=project_data.get("description"),
                    project_location=project_data.get("project_location"),
                    latitude=project_data.get("latitude"),
                    longitude=project_data.get("longitude"),
                    budget=project_data.get("budget"),
                    status=ProjectStatus.TENDERED,  # Default for scraped projects
                    department=project_data.get("department"),
                    start_date=project_data.get("start_date"),
                    end_date=project_data.get("end_date"),
                    source_url=project_data.get("source_url"),
                    contractor_name=project_data.get("contractor_name")
                )
                
                self.db.add(project)
                saved_count += 1
                
            except Exception as e:
                logger.warning(f"Error saving project: {str(e)}")
                continue
        
        try:
            self.db.commit()
        except Exception as e:
            logger.error(f"Error committing projects: {str(e)}")
            self.db.rollback()
        
        return saved_count
    
    def _save_donations(self, donations: List[Dict[str, Any]]) -> int:
        """Save scraped donations to database"""
        saved_count = 0
        
        for donation_data in donations:
            try:
                # Check if donation already exists
                existing = self.db.query(PoliticalDonation).filter(
                    PoliticalDonation.donor_name == donation_data.get("donor_name"),
                    PoliticalDonation.political_party_name == donation_data.get("political_party_name"),
                    PoliticalDonation.amount == donation_data.get("amount"),
                    PoliticalDonation.donation_date == donation_data.get("donation_date")
                ).first()
                
                if existing:
                    continue
                
                # Create new donation
                donation = PoliticalDonation(
                    donor_name=donation_data.get("donor_name", ""),
                    political_party_name=donation_data.get("political_party_name", ""),
                    amount=donation_data.get("amount", 0.0),
                    donation_date=donation_data.get("donation_date"),
                    source_url=donation_data.get("source_url")
                )
                
                self.db.add(donation)
                saved_count += 1
                
            except Exception as e:
                logger.warning(f"Error saving donation: {str(e)}")
                continue
        
        try:
            self.db.commit()
        except Exception as e:
            logger.error(f"Error committing donations: {str(e)}")
            self.db.rollback()
        
        return saved_count

def run_scraping(db: Session):
    """Run the complete scraping process"""
    manager = ScraperManager(db)
    results = manager.run_all_scrapers()
    
    logger.info(f"Scraping completed. Results: {results}")
    return results

if __name__ == "__main__":
    from database import SessionLocal
    db = SessionLocal()
    try:
        run_scraping(db)
    finally:
        db.close()
