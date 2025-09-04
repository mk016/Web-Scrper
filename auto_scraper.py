#!/usr/bin/env python3
"""
Auto Web Scraper - Automatically scrapes entire website data and saves as JSON
No format selection needed - gets everything!
"""

import os
import json
import sys
from datetime import datetime
from urllib.parse import urlparse
import re

try:
    from firecrawl import FirecrawlApp
    from colorama import Fore, Style, init
    from dotenv import load_dotenv
except ImportError as e:
    print(f"Missing required packages. Please install with: pip install -r requirements.txt")
    print(f"Error: {e}")
    sys.exit(1)

# Initialize colorama for colored output
init(autoreset=True)

# Load environment variables
load_dotenv()

class AutoWebScraper:
    """Automatic web scraper that gets everything and saves as JSON"""
    
    def __init__(self, api_key=None):
        """Initialize the scraper"""
        self.api_key = api_key or os.getenv('FIRECRAWL_API_KEY')
        
        if not self.api_key or self.api_key == 'fc-YOUR-API-KEY-HERE':
            print(f"{Fore.RED}❌ API Key not found!")
            print(f"{Fore.YELLOW}Please set your Firecrawl API key in .env file")
            sys.exit(1)
            
        try:
            self.firecrawl = FirecrawlApp(api_key=self.api_key)
            print(f"{Fore.GREEN}✅ Firecrawl API initialized successfully")
        except Exception as e:
            print(f"{Fore.RED}❌ Failed to initialize Firecrawl API: {e}")
            sys.exit(1)
    
    def format_url(self, url):
        """Format URL to ensure it has proper protocol"""
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        return url
    
    def generate_filename(self, url):
        """Generate safe filename from URL"""
        parsed = urlparse(url)
        domain = parsed.netloc.replace('www.', '')
        safe_name = re.sub(r'[^\w\-_.]', '_', domain)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{safe_name}_{timestamp}"
    
    def scrape_everything(self, url):
        """Scrape entire website data - everything available"""
        url = self.format_url(url)
        
        print(f"{Fore.BLUE}🚀 Scraping everything from: {Fore.WHITE}{url}")
        print(f"{Fore.YELLOW}📋 Getting all available data...")
        
        try:
            # Scrape the website - Firecrawl returns a Document object
            result = self.firecrawl.scrape(url)
            
            if not result:
                print(f"{Fore.RED}❌ No data received")
                return None
            
            # Convert Document object to dictionary for JSON serialization
            scraped_data = {
                'url': url,
                'timestamp': datetime.now().isoformat(),
                'scraped_data': {
                    'markdown': result.markdown if hasattr(result, 'markdown') else None,
                    'html': result.html if hasattr(result, 'html') else None,
                    'links': result.links if hasattr(result, 'links') else None,
                    'screenshot': result.screenshot if hasattr(result, 'screenshot') else None,
                    'metadata': result.metadata if hasattr(result, 'metadata') else None,
                    'raw_content': str(result) if result else None
                }
            }
            
            print(f"{Fore.GREEN}✅ Successfully scraped data!")
            
            # Display summary
            if scraped_data['scraped_data']['markdown']:
                print(f"{Fore.CYAN}📝 Markdown content: {len(scraped_data['scraped_data']['markdown'])} characters")
            if scraped_data['scraped_data']['html']:
                print(f"{Fore.CYAN}🌐 HTML content: {len(scraped_data['scraped_data']['html'])} characters")
            if scraped_data['scraped_data']['links']:
                print(f"{Fore.CYAN}🔗 Links found: {len(scraped_data['scraped_data']['links'])}")
            if scraped_data['scraped_data']['screenshot']:
                print(f"{Fore.CYAN}📷 Screenshot: Captured")
            if scraped_data['scraped_data']['metadata']:
                print(f"{Fore.CYAN}📊 Metadata: Available")
            
            return scraped_data
            
        except Exception as e:
            print(f"{Fore.RED}❌ Scraping failed: {e}")
            return None
    
    def save_to_json(self, data, url):
        """Save scraped data to JSON file"""
        if not data:
            return None
        
        # Create output directory
        output_dir = "scraped_data"
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate filename
        filename = self.generate_filename(url)
        filepath = f"{output_dir}/{filename}.json"
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            print(f"{Fore.GREEN}💾 Data saved to: {filepath}")
            return filepath
            
        except Exception as e:
            print(f"{Fore.RED}❌ Failed to save file: {e}")
            return None
    
    def auto_scrape(self, url):
        """Complete auto-scraping process"""
        print(f"{Fore.MAGENTA}🔥 Auto Web Scraper - Getting Everything!{Style.RESET_ALL}")
        print(f"{Fore.CYAN}=" * 50)
        
        # Scrape everything
        data = self.scrape_everything(url)
        
        if data:
            # Save to JSON
            filepath = self.save_to_json(data, url)
            
            if filepath:
                print(f"\n{Fore.GREEN}🎉 Complete! All website data saved to JSON file")
                print(f"{Fore.WHITE}📁 File: {filepath}")
                
                # Show file size
                try:
                    size = os.path.getsize(filepath)
                    size_mb = size / (1024 * 1024)
                    print(f"{Fore.WHITE}📊 Size: {size_mb:.2f} MB")
                except:
                    pass
                
                return filepath
            else:
                print(f"{Fore.RED}❌ Failed to save data")
                return None
        else:
            print(f"{Fore.RED}❌ Failed to scrape data")
            return None

def main():
    """Main function"""
    print(f"{Fore.MAGENTA}🔥 Auto Web Scraper{Style.RESET_ALL}")
    print(f"{Fore.CYAN}Automatically scrapes entire website and saves as JSON{Style.RESET_ALL}")
    print(f"{Fore.CYAN}=" * 50)
    
    # Initialize scraper
    try:
        scraper = AutoWebScraper()
    except Exception as e:
        print(f"{Fore.RED}Failed to initialize scraper: {e}")
        return
    
    while True:
        # Get URL from user
        url = input(f"\n{Fore.WHITE}Enter website URL (or 'quit' to exit): ").strip()
        
        if url.lower() in ['quit', 'exit', 'q']:
            print(f"{Fore.GREEN}👋 Goodbye!")
            break
        
        if not url:
            print(f"{Fore.RED}❌ Please enter a valid URL")
            continue
        
        # Auto-scrape everything
        result = scraper.auto_scrape(url)
        
        if result:
            print(f"\n{Fore.GREEN}✅ Success! Check the scraped_data folder for your JSON file")
        else:
            print(f"\n{Fore.RED}❌ Failed to scrape website")
        
        # Ask if user wants to continue
        continue_scraping = input(f"\n{Fore.WHITE}Scrape another website? (Y/n): ").strip().lower()
        if continue_scraping == 'n':
            print(f"{Fore.GREEN}👋 Goodbye!")
            break

if __name__ == "__main__":
    main()
