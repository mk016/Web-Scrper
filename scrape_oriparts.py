#!/usr/bin/env python3
"""
Specialized scraper for oriparts.com - gets all data including images
"""

import os
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

try:
    from firecrawl import FirecrawlApp
    from colorama import Fore, Style, init
except ImportError as e:
    print(f"Missing required packages. Please install with: pip install -r requirements.txt")
    print(f"Error: {e}")
    exit(1)

# Initialize colorama
init(autoreset=True)

def scrape_oriparts():
    """Scrape oriparts.com with all available data"""
    
    # Get API key
    api_key = os.getenv('FIRECRAWL_API_KEY')
    if not api_key:
        print(f"{Fore.RED}❌ No API key found in environment")
        return
    
    print(f"{Fore.MAGENTA}🔥 Scraping oriparts.com - Getting All Data!{Style.RESET_ALL}")
    print(f"{Fore.CYAN}=" * 50)
    
    try:
        # Initialize Firecrawl
        firecrawl = FirecrawlApp(api_key=api_key)
        print(f"{Fore.GREEN}✅ Firecrawl API initialized")
        
        # URL to scrape
        url = "https://oriparts.com/"
        print(f"{Fore.BLUE}🚀 Scraping: {url}")
        
        # Scrape the website
        result = firecrawl.scrape(url)
        
        if not result:
            print(f"{Fore.RED}❌ No data received")
            return
        
        print(f"{Fore.GREEN}✅ Successfully scraped data!")
        
        # Extract all available data
        scraped_data = {
            'url': url,
            'timestamp': datetime.now().isoformat(),
            'website': 'oriparts.com',
            'data': {}
        }
        
        # Get all available attributes from the result
        available_attrs = [attr for attr in dir(result) if not attr.startswith('_')]
        print(f"{Fore.CYAN}📋 Available data fields: {available_attrs}")
        
        # Extract each field
        for attr in available_attrs:
            try:
                value = getattr(result, attr)
                if not callable(value) and value is not None:
                    scraped_data['data'][attr] = value
                    print(f"{Fore.CYAN}✅ {attr}: {type(value)} - {len(str(value)) if hasattr(value, '__len__') else 'N/A'} chars")
            except Exception as e:
                print(f"{Fore.YELLOW}⚠️ Could not extract {attr}: {e}")
        
        # Create output directory
        output_dir = "scraped_data"
        os.makedirs(output_dir, exist_ok=True)
        
        # Save to JSON file
        filename = f"{output_dir}/oriparts_complete_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(scraped_data, f, indent=2, ensure_ascii=False, default=str)
        
        print(f"\n{Fore.GREEN}💾 Data saved to: {filename}")
        
        # Show file size
        try:
            size = os.path.getsize(filename)
            size_mb = size / (1024 * 1024)
            print(f"{Fore.WHITE}📊 File size: {size_mb:.2f} MB")
        except:
            pass
        
        # Show summary of what was scraped
        print(f"\n{Fore.CYAN}📊 Summary of scraped data:")
        for key, value in scraped_data['data'].items():
            if isinstance(value, str):
                print(f"  • {key}: {len(value)} characters")
            elif isinstance(value, list):
                print(f"  • {key}: {len(value)} items")
            elif isinstance(value, dict):
                print(f"  • {key}: {len(value)} fields")
            else:
                print(f"  • {key}: {type(value).__name__}")
        
        print(f"\n{Fore.GREEN}🎉 Complete! All oriparts.com data saved to JSON file")
        return filename
        
    except Exception as e:
        print(f"{Fore.RED}❌ Error: {e}")
        return None

if __name__ == "__main__":
    scrape_oriparts()
