"""
Configuration settings for the Web Scraper
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for web scraper settings"""
    
    # API Configuration
    FIRECRAWL_API_KEY = os.getenv('FIRECRAWL_API_KEY')
    
    # Default scraping settings
    DEFAULT_FORMATS = ["markdown", "html", "links"]
    MAX_DISPLAY_CHARS = 1200
    
    # Output settings
    OUTPUT_DIR = "scraped_data"
    SAVE_FILES_DEFAULT = False
    
    # Available formats
    AVAILABLE_FORMATS = [
        "markdown",    # Clean markdown content
        "html",        # Raw HTML source
        "links",       # All links found on page
        "screenshot",  # Page screenshot
        "text",        # Plain text content
        "metadata"     # Page metadata
    ]
    
    # User agent for requests (if needed)
    USER_AGENT = "WebScraper/1.0 (Firecrawl-powered)"
    
    @classmethod
    def validate_config(cls):
        """Validate configuration settings"""
        issues = []
        
        if not cls.FIRECRAWL_API_KEY or cls.FIRECRAWL_API_KEY == 'fc-YOUR-API-KEY-HERE':
            issues.append("FIRECRAWL_API_KEY is not set or using placeholder value")
        
        if not os.path.exists('.env') and not cls.FIRECRAWL_API_KEY:
            issues.append("No .env file found and no API key in environment")
        
        return issues
