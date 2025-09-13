#!/usr/bin/env python3
"""
Janata Audit - Complete Setup Script
This script sets up the entire Janata Audit ecosystem including backend, data extraction, and Flutter app.
"""

import os
import sys
import subprocess
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_command(command, cwd=None, shell=True):
    """Run a command and return the result"""
    try:
        result = subprocess.run(command, shell=shell, cwd=cwd, capture_output=True, text=True)
        if result.returncode != 0:
            logger.error(f"Command failed: {command}")
            logger.error(f"Error: {result.stderr}")
            return False
        logger.info(f"Command successful: {command}")
        return True
    except Exception as e:
        logger.error(f"Error running command {command}: {str(e)}")
        return False

def setup_backend():
    """Setup the FastAPI backend"""
    logger.info("Setting up FastAPI backend...")
    
    backend_dir = Path("backend")
    
    # Install Python dependencies
    if not run_command("pip install -r requirements.txt", cwd=backend_dir):
        logger.error("Failed to install Python dependencies")
        return False
    
    # Create .env file if it doesn't exist
    env_file = backend_dir / ".env"
    if not env_file.exists():
        env_content = """# Database Configuration
DATABASE_URL=mysql://root:password@localhost:3306/janta_audit

# Google AI API Key (Get from https://makersuite.google.com/app/apikey)
GOOGLE_AI_API_KEY=your_google_ai_api_key_here

# JWT Secret Key
JWT_SECRET_KEY=your_jwt_secret_key_here

# SMS Service Configuration (Optional)
SMS_API_KEY=your_sms_api_key_here
SMS_SENDER_ID=JANATA
"""
        with open(env_file, 'w') as f:
            f.write(env_content)
        logger.info("Created .env file with default configuration")
    
    # Initialize database
    if not run_command("python init_db.py", cwd=backend_dir):
        logger.error("Failed to initialize database")
        return False
    
    logger.info("Backend setup completed successfully!")
    return True

def setup_data_engine():
    """Setup the data extraction engine"""
    logger.info("Setting up data extraction engine...")
    
    data_engine_dir = Path("data_engine")
    
    # Install additional dependencies for scraping
    scraping_deps = [
        "selenium",
        "beautifulsoup4",
        "requests",
        "google-generativeai",
        "python-dotenv"
    ]
    
    for dep in scraping_deps:
        if not run_command(f"pip install {dep}"):
            logger.error(f"Failed to install {dep}")
            return False
    
    # Download Chrome driver (for Selenium)
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.service import Service
        from webdriver_manager.chrome import ChromeDriverManager
        
        # This will automatically download and setup ChromeDriver
        ChromeDriverManager().install()
        logger.info("ChromeDriver setup completed")
    except Exception as e:
        logger.warning(f"ChromeDriver setup failed: {str(e)}")
        logger.warning("You may need to manually install ChromeDriver")
    
    logger.info("Data extraction engine setup completed!")
    return True

def setup_flutter():
    """Setup the Flutter application"""
    logger.info("Setting up Flutter application...")
    
    # Check if Flutter is installed
    if not run_command("flutter --version"):
        logger.error("Flutter is not installed. Please install Flutter first.")
        logger.error("Visit: https://flutter.dev/docs/get-started/install")
        return False
    
    # Get Flutter dependencies
    if not run_command("flutter pub get"):
        logger.error("Failed to get Flutter dependencies")
        return False
    
    # Check for any Flutter issues
    if not run_command("flutter doctor"):
        logger.warning("Flutter doctor found some issues. Please resolve them.")
    
    logger.info("Flutter application setup completed!")
    return True

def create_startup_scripts():
    """Create startup scripts for easy development"""
    
    # Backend startup script
    backend_script = """#!/bin/bash
echo "Starting Janata Audit Backend..."
cd backend
python main.py
"""
    
    with open("start_backend.sh", "w") as f:
        f.write(backend_script)
    
    # Data extraction script
    data_script = """#!/bin/bash
echo "Starting Janata Audit Data Extraction..."
cd data_engine
python run_data_extraction.py
"""
    
    with open("start_data_extraction.sh", "w") as f:
        f.write(data_script)
    
    # Flutter startup script
    flutter_script = """#!/bin/bash
echo "Starting Janata Audit Flutter App..."
flutter run
"""
    
    with open("start_flutter.sh", "w") as f:
        f.write(flutter_script)
    
    # Make scripts executable (Unix/Linux/Mac)
    if os.name != 'nt':  # Not Windows
        os.chmod("start_backend.sh", 0o755)
        os.chmod("start_data_extraction.sh", 0o755)
        os.chmod("start_flutter.sh", 0o755)
    
    logger.info("Startup scripts created successfully!")

def create_documentation():
    """Create comprehensive documentation"""
    
    readme_content = """# Janata Audit - AI-Powered Public Accountability Ecosystem

## Overview
Janata Audit is a comprehensive platform that tracks government infrastructure projects, political donations, and public spending across India. It uses AI to detect suspicious connections and anomalies, while allowing citizens to provide feedback and report issues.

## Features
- **Project Tracking**: Monitor government infrastructure projects across India
- **Political Donation Analysis**: Track political donations and detect conflicts of interest
- **AI-Powered Anomaly Detection**: Automatically detect suspicious patterns and connections
- **Community Feedback**: Citizens can report issues and provide feedback on projects
- **Interactive Maps**: Visualize projects and data on interactive maps
- **Real-time Data**: Continuously updated data from 50+ government websites

## Architecture
- **Backend**: FastAPI + MySQL + SQLAlchemy
- **Frontend**: Flutter (Android, iOS, Web)
- **Data Engine**: Python scrapers + AI analysis
- **AI**: Google Generative AI for anomaly detection

## Quick Start

### Prerequisites
- Python 3.8+
- Flutter SDK
- MySQL/XAMPP
- Chrome browser (for web scraping)

### Setup
1. Clone the repository
2. Run the setup script: `python setup_complete.py`
3. Configure your `.env` file in the backend directory
4. Start the backend: `./start_backend.sh`
5. Run data extraction: `./start_data_extraction.sh`
6. Start the Flutter app: `./start_flutter.sh`

### Configuration
Edit `backend/.env` file with your configuration:
- Database connection details
- Google AI API key
- SMS service credentials (optional)

## API Endpoints
- `GET /projects` - Get all projects with filtering
- `GET /projects/{id}` - Get specific project details
- `POST /feedback` - Submit user feedback
- `GET /donations/by_party/{party}` - Get donations by political party
- `GET /red-flags` - Get AI-detected anomalies

## Data Sources
The platform scrapes data from 50+ government websites including:
- Central Public Procurement Portal
- Election Commission of India
- National Highways Authority of India
- Smart Cities Mission
- State-level tender portals
- Municipal corporation websites

## Contributing
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License
MIT License - see LICENSE file for details

## Support
For support and questions, please open an issue on GitHub.
"""
    
    with open("README.md", "w") as f:
        f.write(readme_content)
    
    logger.info("Documentation created successfully!")

def main():
    """Main setup function"""
    logger.info("Starting Janata Audit complete setup...")
    
    # Check if we're in the right directory
    if not Path("backend").exists() or not Path("lib").exists():
        logger.error("Please run this script from the project root directory")
        sys.exit(1)
    
    success = True
    
    # Setup backend
    if not setup_backend():
        success = False
        logger.error("Backend setup failed")
    
    # Setup data engine
    if not setup_data_engine():
        success = False
        logger.error("Data engine setup failed")
    
    # Setup Flutter
    if not setup_flutter():
        success = False
        logger.error("Flutter setup failed")
    
    # Create startup scripts
    create_startup_scripts()
    
    # Create documentation
    create_documentation()
    
    if success:
        logger.info("""
        ========================================
        JANATA AUDIT SETUP COMPLETED!
        ========================================
        
        Next steps:
        1. Configure your database in backend/.env
        2. Add your Google AI API key in backend/.env
        3. Start the backend: ./start_backend.sh
        4. Run data extraction: ./start_data_extraction.sh
        5. Start the Flutter app: ./start_flutter.sh
        
        For detailed instructions, see README.md
        ========================================
        """)
    else:
        logger.error("Setup completed with errors. Please check the logs above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
