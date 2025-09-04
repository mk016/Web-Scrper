#!/usr/bin/env python3
"""
Simple Web Scraper - A simplified version based on your original prompt
"""

from firecrawl import FirecrawlApp
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def scrape_website(api_key, url, formats=["markdown", "html", "json", "links", "screenshot"]):
    """
    Firecrawl API ka use karke kisi bhi website ka data multiple formats me scrape karta hai.

    Args:
        api_key (str): Apni Firecrawl API key
        url (str): Website ka URL (http se shuru hone wala poora link)
        formats (list): Kis-kis format me data chahiye (markdown, html, json, links, screenshot, summary)

    Returns:
        dict: Scraped data har format ke naam ke sath
    """
    print(f"Scraping: {url}")
    
    # Ensure URL has proper protocol
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    try:
        firecrawl = FirecrawlApp(api_key=api_key)
        
        # Use the correct method and format the request properly
        scrape_options = {
            'formats': formats
        }
        
        result = firecrawl.scrape(url, scrape_options)
        
        if result and result.get('success', True):
            # Display results
            for key, value in result.items():
                if key not in ['success'] and value:
                    print(f"\n=== {key.upper()} ===\n")
                    
                    # Handle different data types
                    if isinstance(value, dict):
                        import json
                        content = json.dumps(value, indent=2, ensure_ascii=False)
                    elif isinstance(value, list):
                        content = '\n'.join(str(item) for item in value)
                    else:
                        content = str(value)
                    
                    # Print first 1200 characters
                    print(content[:1200])
                    if len(content) > 1200:
                        print("\n...[truncated]\n")
            
            return result
        else:
            print(f"Scraping failed: {result.get('error', 'Unknown error')}")
            return None
            
    except Exception as e:
        print("Scraping failed:", e)
        return None

# ---------- USER SECTION ----------
def main():
    # Try to get API key from environment first, then prompt user
    API_KEY = os.getenv('FIRECRAWL_API_KEY')
    
    if not API_KEY or API_KEY == 'fc-YOUR-API-KEY-HERE':
        print("Please set your FIRECRAWL_API_KEY in .env file or environment variables")
        print("Get your API key from: https://www.firecrawl.dev/")
        API_KEY = input("Enter your Firecrawl API Key: ").strip()
        
        if not API_KEY:
            print("API Key is required to proceed.")
            return

    # URL input se le ya manually set karein
    URL = input("Scrape karne ka website URL dijiye: ")
    
    if not URL:
        print("URL is required!")
        return
    
    # Default formats - aap customize kar sakte hain
    formats = ['markdown', 'html', 'links']
    
    # Optional: Ask user for specific formats
    custom_formats = input(f"Enter custom formats (comma-separated) or press Enter for default ({', '.join(formats)}): ").strip()
    if custom_formats:
        formats = [f.strip() for f in custom_formats.split(',')]
    
    print(f"\nUsing formats: {formats}")
    
    # Scrape the website
    result = scrape_website(API_KEY, URL, formats)
    
    if result:
        print(f"\n✅ Scraping completed successfully!")
    else:
        print(f"\n❌ Scraping failed!")

if __name__ == "__main__":
    main()
