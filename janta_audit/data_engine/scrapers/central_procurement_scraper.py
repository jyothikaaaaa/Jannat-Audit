from .base_scraper import BaseScraper
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
import logging
import time
import re
from typing import List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class CentralProcurementScraper(BaseScraper):
    """Scraper for Central Public Procurement Portal (eprocure.gov.in)"""
    
    def __init__(self, headless: bool = True):
        super().__init__(headless)
        self.base_url = "https://eprocure.gov.in/cppp/"
    
    def scrape_projects(self) -> List[Dict[str, Any]]:
        """Scrape tender/project data from CPP portal"""
        projects = []
        
        try:
            self.setup_driver()
            
            # Navigate to the main portal
            self.driver.get(self.base_url)
            time.sleep(3)
            
            # Look for tender listings
            tender_links = self.safe_find_elements(By.CSS_SELECTOR, "a[href*='tender']")
            
            for link in tender_links[:10]:  # Limit to first 10 for testing
                try:
                    # Click on tender link
                    self.driver.execute_script("arguments[0].click();", link)
                    time.sleep(2)
                    
                    # Extract tender details
                    project_data = self._extract_tender_details()
                    if project_data:
                        projects.append(project_data)
                    
                    # Go back
                    self.driver.back()
                    time.sleep(1)
                    
                except Exception as e:
                    logger.warning(f"Error processing tender link: {str(e)}")
                    continue
            
            logger.info(f"Scraped {len(projects)} projects from Central Procurement Portal")
            
        except Exception as e:
            logger.error(f"Error scraping Central Procurement Portal: {str(e)}")
        
        finally:
            self.close_driver()
        
        return projects
    
    def _extract_tender_details(self) -> Dict[str, Any]:
        """Extract details from a tender page"""
        try:
            # Extract tender title
            title_element = self.safe_find_element(By.CSS_SELECTOR, "h1, .tender-title, .title")
            title = self.extract_text_safe(title_element)
            
            # Extract description
            desc_element = self.safe_find_element(By.CSS_SELECTOR, ".description, .tender-desc, p")
            description = self.extract_text_safe(desc_element)
            
            # Extract budget/estimated value
            budget_element = self.safe_find_element(By.XPATH, "//*[contains(text(), 'Estimated') or contains(text(), 'Value') or contains(text(), 'Budget')]")
            budget = self.extract_text_safe(budget_element)
            
            # Extract location
            location_element = self.safe_find_element(By.XPATH, "//*[contains(text(), 'Location') or contains(text(), 'Address')]")
            location = self.extract_text_safe(location_element)
            
            # Extract department
            dept_element = self.safe_find_element(By.XPATH, "//*[contains(text(), 'Department') or contains(text(), 'Ministry')]")
            department = self.extract_text_safe(dept_element)
            
            # Extract dates
            date_elements = self.safe_find_elements(By.XPATH, "//*[contains(text(), 'Date')]")
            start_date = None
            end_date = None
            
            for date_elem in date_elements:
                date_text = self.extract_text_safe(date_elem)
                if 'start' in date_text.lower() or 'opening' in date_text.lower():
                    start_date = self.parse_date(date_text)
                elif 'end' in date_text.lower() or 'closing' in date_text.lower():
                    end_date = self.parse_date(date_text)
            
            return {
                "project_name": title,
                "description": description,
                "project_location": location,
                "budget": budget,
                "department": department,
                "start_date": start_date,
                "end_date": end_date,
                "source_url": self.driver.current_url,
                "status": "Tendered"
            }
            
        except Exception as e:
            logger.warning(f"Error extracting tender details: {str(e)}")
            return None
    
    def scrape_donations(self) -> List[Dict[str, Any]]:
        """Central Procurement Portal doesn't have donations, return empty list"""
        return []
