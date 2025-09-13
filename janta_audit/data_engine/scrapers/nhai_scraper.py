from .base_scraper import BaseScraper
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
import logging
import time
import re
from typing import List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class NHAIScraper(BaseScraper):
    """Scraper for National Highways Authority of India (nhai.gov.in)"""
    
    def __init__(self, headless: bool = True):
        super().__init__(headless)
        self.base_url = "https://nhai.gov.in"
    
    def scrape_projects(self) -> List[Dict[str, Any]]:
        """Scrape highway project data from NHAI"""
        projects = []
        
        try:
            self.setup_driver()
            
            # Navigate to NHAI projects page
            self.driver.get(f"{self.base_url}/projects")
            time.sleep(3)
            
            # Look for project listings
            project_links = self.safe_find_elements(By.CSS_SELECTOR, "a[href*='project'], .project-item a")
            
            for link in project_links[:15]:  # Limit to first 15 for testing
                try:
                    # Click on project link
                    self.driver.execute_script("arguments[0].click();", link)
                    time.sleep(2)
                    
                    # Extract project details
                    project_data = self._extract_project_details()
                    if project_data:
                        projects.append(project_data)
                    
                    # Go back
                    self.driver.back()
                    time.sleep(1)
                    
                except Exception as e:
                    logger.warning(f"Error processing project link: {str(e)}")
                    continue
            
            logger.info(f"Scraped {len(projects)} projects from NHAI")
            
        except Exception as e:
            logger.error(f"Error scraping NHAI: {str(e)}")
        
        finally:
            self.close_driver()
        
        return projects
    
    def _extract_project_details(self) -> Dict[str, Any]:
        """Extract details from a project page"""
        try:
            # Extract project title
            title_element = self.safe_find_element(By.CSS_SELECTOR, "h1, .project-title, .title")
            title = self.extract_text_safe(title_element)
            
            # Extract description
            desc_element = self.safe_find_element(By.CSS_SELECTOR, ".description, .project-desc, .content p")
            description = self.extract_text_safe(desc_element)
            
            # Extract project value/cost
            budget_element = self.safe_find_element(By.XPATH, "//*[contains(text(), 'Cost') or contains(text(), 'Value') or contains(text(), 'Budget') or contains(text(), 'Amount')]")
            budget = self.extract_text_safe(budget_element)
            
            # Extract location/route
            location_element = self.safe_find_element(By.XPATH, "//*[contains(text(), 'Route') or contains(text(), 'Location') or contains(text(), 'From') or contains(text(), 'To')]")
            location = self.extract_text_safe(location_element)
            
            # Extract contractor
            contractor_element = self.safe_find_element(By.XPATH, "//*[contains(text(), 'Contractor') or contains(text(), 'Agency') or contains(text(), 'Company')]")
            contractor = self.extract_text_safe(contractor_element)
            
            # Extract status
            status_element = self.safe_find_element(By.XPATH, "//*[contains(text(), 'Status') or contains(text(), 'Progress')]")
            status_text = self.extract_text_safe(status_element)
            status = self._parse_status(status_text)
            
            # Extract dates
            date_elements = self.safe_find_elements(By.XPATH, "//*[contains(text(), 'Date')]")
            start_date = None
            end_date = None
            
            for date_elem in date_elements:
                date_text = self.extract_text_safe(date_elem)
                if 'start' in date_text.lower() or 'commence' in date_text.lower():
                    start_date = self.parse_date(date_text)
                elif 'end' in date_text.lower() or 'completion' in date_text.lower():
                    end_date = self.parse_date(date_text)
            
            # Extract coordinates if available
            lat, lon = self._extract_coordinates()
            
            return {
                "project_name": title,
                "description": description,
                "project_location": location,
                "latitude": lat,
                "longitude": lon,
                "budget": budget,
                "department": "National Highways Authority of India",
                "start_date": start_date,
                "end_date": end_date,
                "source_url": self.driver.current_url,
                "contractor_name": contractor,
                "status": status
            }
            
        except Exception as e:
            logger.warning(f"Error extracting project details: {str(e)}")
            return None
    
    def _parse_status(self, status_text: str) -> str:
        """Parse project status from text"""
        if not status_text:
            return "Ongoing"
        
        status_text = status_text.lower()
        if 'completed' in status_text or 'finished' in status_text:
            return "Completed"
        elif 'tender' in status_text or 'bidding' in status_text:
            return "Tendered"
        elif 'ongoing' in status_text or 'progress' in status_text:
            return "Ongoing"
        else:
            return "Ongoing"
    
    def _extract_coordinates(self) -> tuple:
        """Extract latitude and longitude if available"""
        try:
            # Look for coordinate patterns in the page
            coord_elements = self.safe_find_elements(By.XPATH, "//*[contains(text(), '°') or contains(text(), 'N') or contains(text(), 'E')]")
            
            for elem in coord_elements:
                text = self.extract_text_safe(elem)
                # Look for coordinate patterns like "12.9716°N, 77.5946°E"
                coord_pattern = r'(\d+\.?\d*)°?[NS]?,?\s*(\d+\.?\d*)°?[EW]?'
                match = re.search(coord_pattern, text)
                if match:
                    lat = float(match.group(1))
                    lon = float(match.group(2))
                    return lat, lon
            
            return None, None
            
        except Exception as e:
            logger.warning(f"Error extracting coordinates: {str(e)}")
            return None, None
    
    def scrape_donations(self) -> List[Dict[str, Any]]:
        """NHAI doesn't have donations, return empty list"""
        return []
