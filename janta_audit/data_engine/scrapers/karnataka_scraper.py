from .base_scraper import BaseScraper
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
import logging
import time
import re
from typing import List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class KarnatakaScraper(BaseScraper):
    """Scraper for Karnataka state government portals"""
    
    def __init__(self, headless: bool = True):
        super().__init__(headless)
        self.portals = [
            "https://eproc.karnataka.gov.in",  # e-Procurement
            "https://bdabangalore.org",  # BDA
            "https://bwssb.karnataka.gov.in",  # BWSSB
            "https://bescom.karnataka.gov.in",  # BESCOM
            "https://mybmtc.karnataka.gov.in",  # BMTC
        ]
    
    def scrape_projects(self) -> List[Dict[str, Any]]:
        """Scrape project data from all Karnataka portals"""
        all_projects = []
        
        for portal_url in self.portals:
            try:
                projects = self._scrape_portal_projects(portal_url)
                all_projects.extend(projects)
            except Exception as e:
                logger.error(f"Error scraping {portal_url}: {str(e)}")
                continue
        
        logger.info(f"Scraped {len(all_projects)} total projects from Karnataka portals")
        return all_projects
    
    def _scrape_portal_projects(self, portal_url: str) -> List[Dict[str, Any]]:
        """Scrape projects from a specific portal"""
        projects = []
        
        try:
            self.setup_driver()
            
            # Navigate to portal
            self.driver.get(portal_url)
            time.sleep(3)
            
            # Look for project/tender listings
            project_links = self.safe_find_elements(By.CSS_SELECTOR, 
                "a[href*='tender'], a[href*='project'], .tender-link, .project-link")
            
            for link in project_links[:15]:  # Limit for testing
                try:
                    # Click on project link
                    self.driver.execute_script("arguments[0].click();", link)
                    time.sleep(2)
                    
                    # Extract project details
                    project_data = self._extract_project_details(portal_url)
                    if project_data:
                        projects.append(project_data)
                    
                    # Go back
                    self.driver.back()
                    time.sleep(1)
                    
                except Exception as e:
                    logger.warning(f"Error processing project link: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"Error scraping portal {portal_url}: {str(e)}")
        
        finally:
            self.close_driver()
        
        return projects
    
    def _extract_project_details(self, portal_url: str) -> Dict[str, Any]:
        """Extract details from a project page"""
        try:
            # Extract project title
            title_element = self.safe_find_element(By.CSS_SELECTOR, 
                "h1, h2, .tender-title, .project-title, .title")
            title = self.extract_text_safe(title_element)
            
            # Extract description
            desc_element = self.safe_find_element(By.CSS_SELECTOR, 
                ".description, .tender-desc, .project-desc, .content p")
            description = self.extract_text_safe(desc_element)
            
            # Extract budget/estimated value
            budget_element = self.safe_find_element(By.XPATH, 
                "//*[contains(text(), 'Estimated') or contains(text(), 'Value') or contains(text(), 'Budget') or contains(text(), 'Cost')]")
            budget = self.extract_text_safe(budget_element)
            
            # Extract location
            location_element = self.safe_find_element(By.XPATH, 
                "//*[contains(text(), 'Location') or contains(text(), 'Address') or contains(text(), 'Area')]")
            location = self.extract_text_safe(location_element)
            
            # Extract department based on portal
            department = self._get_department_from_portal(portal_url)
            
            # Extract contractor
            contractor_element = self.safe_find_element(By.XPATH, 
                "//*[contains(text(), 'Contractor') or contains(text(), 'Agency') or contains(text(), 'Company')]")
            contractor = self.extract_text_safe(contractor_element)
            
            # Extract status
            status_element = self.safe_find_element(By.XPATH, 
                "//*[contains(text(), 'Status') or contains(text(), 'Progress')]")
            status_text = self.extract_text_safe(status_element)
            status = self._parse_status(status_text)
            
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
            
            # Extract coordinates if available
            lat, lon = self._extract_coordinates()
            
            return {
                "project_name": title,
                "description": description,
                "project_location": location,
                "latitude": lat,
                "longitude": lon,
                "budget": budget,
                "department": department,
                "start_date": start_date,
                "end_date": end_date,
                "source_url": self.driver.current_url,
                "contractor_name": contractor,
                "status": status,
                "state": "Karnataka",
                "city": self._extract_city_from_location(location)
            }
            
        except Exception as e:
            logger.warning(f"Error extracting project details: {str(e)}")
            return None
    
    def _get_department_from_portal(self, portal_url: str) -> str:
        """Get department name based on portal URL"""
        if "bdabangalore" in portal_url:
            return "Bangalore Development Authority"
        elif "bwssb" in portal_url:
            return "Bangalore Water Supply and Sewerage Board"
        elif "bescom" in portal_url:
            return "Bangalore Electricity Supply Company"
        elif "bmtc" in portal_url:
            return "Bangalore Metropolitan Transport Corporation"
        else:
            return "Karnataka State Government"
    
    def _extract_city_from_location(self, location: str) -> str:
        """Extract city name from location string"""
        if not location:
            return "Bangalore"
        
        # Common cities in Karnataka
        cities = ["Bangalore", "Mysore", "Hubli", "Mangalore", "Belgaum", "Gulbarga", "Davanagere", "Bellary"]
        
        for city in cities:
            if city.lower() in location.lower():
                return city
        
        return "Bangalore"  # Default to Bangalore
    
    def _extract_coordinates(self) -> tuple:
        """Extract latitude and longitude if available"""
        try:
            # Look for coordinate patterns in the page
            coord_elements = self.safe_find_elements(By.XPATH, 
                "//*[contains(text(), '°') or contains(text(), 'N') or contains(text(), 'E')]")
            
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
    
    def scrape_donations(self) -> List[Dict[str, Any]]:
        """Karnataka portals don't have donations, return empty list"""
        return []