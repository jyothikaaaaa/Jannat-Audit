from abc import ABC, abstractmethod
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import requests
import time
import logging
from typing import List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class BaseScraper(ABC):
    """Base class for all government website scrapers"""
    
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.driver = None
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def setup_driver(self):
        """Setup Chrome driver with options"""
        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.implicitly_wait(10)
    
    def close_driver(self):
        """Close the driver"""
        if self.driver:
            self.driver.quit()
    
    @abstractmethod
    def scrape_projects(self) -> List[Dict[str, Any]]:
        """Scrape projects from the target website"""
        pass
    
    @abstractmethod
    def scrape_donations(self) -> List[Dict[str, Any]]:
        """Scrape political donations from the target website"""
        pass
    
    def safe_find_element(self, by, value, timeout=10):
        """Safely find an element with timeout"""
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, value))
            )
            return element
        except Exception as e:
            logger.warning(f"Element not found: {by}={value}, Error: {str(e)}")
            return None
    
    def safe_find_elements(self, by, value, timeout=10):
        """Safely find multiple elements with timeout"""
        try:
            elements = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_all_elements_located((by, value))
            )
            return elements
        except Exception as e:
            logger.warning(f"Elements not found: {by}={value}, Error: {str(e)}")
            return []
    
    def extract_text_safe(self, element):
        """Safely extract text from element"""
        if element:
            return element.text.strip()
        return ""
    
    def extract_attribute_safe(self, element, attribute):
        """Safely extract attribute from element"""
        if element:
            return element.get_attribute(attribute)
        return ""
    
    def parse_date(self, date_str: str) -> datetime:
        """Parse date string to datetime object"""
        if not date_str:
            return None
        
        # Common date formats in Indian government websites
        date_formats = [
            "%d-%m-%Y",
            "%d/%m/%Y",
            "%Y-%m-%d",
            "%d %B %Y",
            "%d %b %Y",
            "%B %d, %Y",
            "%b %d, %Y"
        ]
        
        for fmt in date_formats:
            try:
                return datetime.strptime(date_str.strip(), fmt)
            except ValueError:
                continue
        
        logger.warning(f"Could not parse date: {date_str}")
        return None
    
    def parse_budget(self, budget_str: str) -> float:
        """Parse budget string to float value"""
        if not budget_str:
            return None
        
        import re
        
        # Remove currency symbols and extra text
        cleaned = re.sub(r'[^\d.,]', '', budget_str)
        
        # Handle lakhs and crores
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
                max_number = max([float(n.replace(',', '')) for n in numbers])
                return max_number * multiplier
        except:
            pass
        
        return None
