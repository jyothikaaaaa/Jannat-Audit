from .base_scraper import BaseScraper
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
import logging
import time
from typing import List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class ECIScraper(BaseScraper):
    """Scraper for Election Commission of India donation data"""
    
    def __init__(self, headless: bool = True):
        super().__init__(headless)
        self.base_url = "https://eci.gov.in"
    
    def scrape_donations(self) -> List[Dict[str, Any]]:
        """Scrape political donations from ECI website"""
        donations = []
        
        try:
            self.setup_driver()
            
            # Navigate to ECI donations page
            self.driver.get(f"{self.base_url}/donations")
            
            # Wait for page to load
            time.sleep(3)
            
            # Look for donation data tables
            tables = self.safe_find_elements(By.TAG_NAME, "table")
            
            for table in tables:
                rows = table.find_elements(By.TAG_NAME, "tr")
                
                for row in rows[1:]:  # Skip header row
                    cells = row.find_elements(By.TAG_NAME, "td")
                    
                    if len(cells) >= 4:  # Ensure we have enough columns
                        donation = {
                            "donor_name": self.extract_text_safe(cells[0]),
                            "political_party_name": self.extract_text_safe(cells[1]),
                            "amount": self.parse_budget(self.extract_text_safe(cells[2])),
                            "donation_date": self.parse_date(self.extract_text_safe(cells[3])),
                            "source_url": self.driver.current_url
                        }
                        
                        if donation["donor_name"] and donation["amount"]:
                            donations.append(donation)
            
            logger.info(f"Scraped {len(donations)} donations from ECI")
            
        except Exception as e:
            logger.error(f"Error scraping ECI donations: {str(e)}")
        
        finally:
            self.close_driver()
        
        return donations
    
    def scrape_projects(self) -> List[Dict[str, Any]]:
        """ECI doesn't have projects, return empty list"""
        return []
