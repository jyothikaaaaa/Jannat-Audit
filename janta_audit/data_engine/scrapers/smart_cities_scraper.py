from .base_scraper import BaseScraper
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
import logging
import time
import re
from typing import List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class SmartCitiesScraper(BaseScraper):
    """Scraper for Smart Cities Mission (smartcities.gov.in)"""
    
    def __init__(self, headless: bool = True):
        super().__init__(headless)
        self.base_url = "https://smartcities.gov.in"
    
    def scrape_projects(self) -> List[Dict[str, Any]]:
        """Scrape smart city project data"""
        projects = []
        
        try:
            self.setup_driver()
            
            # Navigate to projects page
            self.driver.get(f"{self.base_url}/projects")
            time.sleep(3)
            
            # Look for project cards or listings
            project_elements = self.safe_find_elements(By.CSS_SELECTOR, ".project-card, .project-item, .card")
            
            for element in project_elements[:20]:  # Limit to first 20 for testing
                try:
                    project_data = self._extract_project_from_card(element)
                    if project_data:
                        projects.append(project_data)
                    
                except Exception as e:
                    logger.warning(f"Error processing project card: {str(e)}")
                    continue
            
            # Also try to find project links
            project_links = self.safe_find_elements(By.CSS_SELECTOR, "a[href*='project']")
            
            for link in project_links[:10]:  # Limit to first 10 for testing
                try:
                    # Click on project link
                    self.driver.execute_script("arguments[0].click();", link)
                    time.sleep(2)
                    
                    # Extract detailed project information
                    detailed_data = self._extract_detailed_project_info()
                    if detailed_data:
                        projects.append(detailed_data)
                    
                    # Go back
                    self.driver.back()
                    time.sleep(1)
                    
                except Exception as e:
                    logger.warning(f"Error processing project link: {str(e)}")
                    continue
            
            logger.info(f"Scraped {len(projects)} projects from Smart Cities Mission")
            
        except Exception as e:
            logger.error(f"Error scraping Smart Cities Mission: {str(e)}")
        
        finally:
            self.close_driver()
        
        return projects
    
    def _extract_project_from_card(self, element) -> Dict[str, Any]:
        """Extract project data from a project card element"""
        try:
            # Extract title
            title_element = element.find_element(By.CSS_SELECTOR, "h3, h4, .title, .project-title")
            title = self.extract_text_safe(title_element)
            
            # Extract description
            desc_element = element.find_element(By.CSS_SELECTOR, "p, .description, .desc")
            description = self.extract_text_safe(desc_element)
            
            # Extract city/location
            location_element = element.find_element(By.CSS_SELECTOR, ".location, .city, .place")
            location = self.extract_text_safe(location_element)
            
            # Extract budget/cost
            budget_element = element.find_element(By.CSS_SELECTOR, ".budget, .cost, .amount")
            budget = self.extract_text_safe(budget_element)
            
            # Extract status
            status_element = element.find_element(By.CSS_SELECTOR, ".status, .progress")
            status_text = self.extract_text_safe(status_element)
            status = self._parse_status(status_text)
            
            return {
                "project_name": title,
                "description": description,
                "project_location": location,
                "budget": budget,
                "department": "Smart Cities Mission",
                "status": status,
                "source_url": self.driver.current_url
            }
            
        except Exception as e:
            logger.warning(f"Error extracting project from card: {str(e)}")
            return None
    
    def _extract_detailed_project_info(self) -> Dict[str, Any]:
        """Extract detailed project information from project detail page"""
        try:
            # Extract project title
            title_element = self.safe_find_element(By.CSS_SELECTOR, "h1, .project-title, .title")
            title = self.extract_text_safe(title_element)
            
            # Extract description
            desc_element = self.safe_find_element(By.CSS_SELECTOR, ".description, .project-desc, .content")
            description = self.extract_text_safe(desc_element)
            
            # Extract project details from table or structured data
            details_table = self.safe_find_element(By.CSS_SELECTOR, "table, .details-table")
            
            project_data = {
                "project_name": title,
                "description": description,
                "department": "Smart Cities Mission",
                "source_url": self.driver.current_url
            }
            
            if details_table:
                rows = details_table.find_elements(By.TAG_NAME, "tr")
                
                for row in rows:
                    cells = row.find_elements(By.TAG_NAME, "td")
                    if len(cells) >= 2:
                        key = self.extract_text_safe(cells[0]).lower()
                        value = self.extract_text_safe(cells[1])
                        
                        if 'location' in key or 'city' in key:
                            project_data["project_location"] = value
                        elif 'budget' in key or 'cost' in key or 'amount' in key:
                            project_data["budget"] = value
                        elif 'contractor' in key or 'agency' in key:
                            project_data["contractor_name"] = value
                        elif 'status' in key or 'progress' in key:
                            project_data["status"] = self._parse_status(value)
                        elif 'start' in key and 'date' in key:
                            project_data["start_date"] = self.parse_date(value)
                        elif 'end' in key and 'date' in key:
                            project_data["end_date"] = self.parse_date(value)
            
            return project_data
            
        except Exception as e:
            logger.warning(f"Error extracting detailed project info: {str(e)}")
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
        elif 'ongoing' in status_text or 'progress' in status_text or 'under' in status_text:
            return "Ongoing"
        else:
            return "Ongoing"
    
    def scrape_donations(self) -> List[Dict[str, Any]]:
        """Smart Cities Mission doesn't have donations, return empty list"""
        return []
