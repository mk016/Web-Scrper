#!/usr/bin/env python3
"""
Advanced Web Scraper using Firecrawl API
Supports multiple output formats with comprehensive error handling
"""

import os
import sys
import json
from typing import Dict, List, Optional, Any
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

class WebScraper:
    """Advanced web scraper using Firecrawl API with multiple output formats"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the scraper with API key
        
        Args:
            api_key: Firecrawl API key (if not provided, will try to load from environment)
        """
        self.api_key = api_key or os.getenv('FIRECRAWL_API_KEY')
        
        if not self.api_key or self.api_key == 'fc-YOUR-API-KEY-HERE':
            print(f"{Fore.RED}❌ API Key not found!")
            print(f"{Fore.YELLOW}Please set your Firecrawl API key in:")
            print(f"  1. Environment variable: FIRECRAWL_API_KEY")
            print(f"  2. .env file")
            print(f"  3. Pass directly to the constructor")
            print(f"{Fore.CYAN}Get your API key from: https://www.firecrawl.dev/")
            sys.exit(1)
            
        try:
            self.firecrawl = FirecrawlApp(api_key=self.api_key)
            print(f"{Fore.GREEN}✅ Firecrawl API initialized successfully")
        except Exception as e:
            print(f"{Fore.RED}❌ Failed to initialize Firecrawl API: {e}")
            sys.exit(1)
    
    def validate_url(self, url: str) -> bool:
        """
        Validate if the provided URL is properly formatted
        
        Args:
            url: URL to validate
            
        Returns:
            bool: True if URL is valid, False otherwise
        """
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except Exception:
            return False
    
    def format_url(self, url: str) -> str:
        """
        Format URL to ensure it has proper protocol
        
        Args:
            url: URL to format
            
        Returns:
            str: Properly formatted URL
        """
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        return url
    
    def print_section(self, title: str, content: Any, max_chars: int = 1200) -> None:
        """
        Print a formatted section of scraped content
        
        Args:
            title: Section title
            content: Content to display
            max_chars: Maximum characters to display
        """
        print(f"\n{Fore.CYAN}{'='*20} {title.upper()} {'='*20}{Style.RESET_ALL}")
        
        if isinstance(content, dict):
            content_str = json.dumps(content, indent=2, ensure_ascii=False)
        elif isinstance(content, list):
            content_str = '\n'.join(str(item) for item in content)
        else:
            content_str = str(content)
        
        if len(content_str) > max_chars:
            print(content_str[:max_chars])
            print(f"{Fore.YELLOW}...[Content truncated - showing first {max_chars} characters]{Style.RESET_ALL}")
        else:
            print(content_str)
        
        print(f"{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
    
    def save_to_file(self, data: Dict[str, Any], url: str, output_dir: str = "scraped_data") -> None:
        """
        Save scraped data to files
        
        Args:
            data: Scraped data dictionary
            url: Source URL
            output_dir: Directory to save files
        """
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate safe filename from URL
        safe_name = re.sub(r'[^\w\-_.]', '_', urlparse(url).netloc)
        
        for format_type, content in data.items():
            if content:
                if format_type == 'screenshot':
                    # Handle screenshot (base64 data)
                    filename = f"{output_dir}/{safe_name}_screenshot.png"
                    try:
                        import base64
                        with open(filename, 'wb') as f:
                            # Assuming content is base64 encoded
                            if isinstance(content, str) and content.startswith('data:image'):
                                # Remove data URL prefix
                                base64_data = content.split(',')[1]
                                f.write(base64.b64decode(base64_data))
                            else:
                                f.write(content)
                        print(f"{Fore.GREEN}📷 Screenshot saved: {filename}")
                    except Exception as e:
                        print(f"{Fore.RED}❌ Failed to save screenshot: {e}")
                else:
                    # Handle text-based content
                    extension = 'json' if format_type == 'json' else 'txt'
                    filename = f"{output_dir}/{safe_name}_{format_type}.{extension}"
                    
                    try:
                        with open(filename, 'w', encoding='utf-8') as f:
                            if isinstance(content, dict):
                                json.dump(content, f, indent=2, ensure_ascii=False)
                            elif isinstance(content, list):
                                f.write('\n'.join(str(item) for item in content))
                            else:
                                f.write(str(content))
                        print(f"{Fore.GREEN}💾 Saved {format_type}: {filename}")
                    except Exception as e:
                        print(f"{Fore.RED}❌ Failed to save {format_type}: {e}")
    
    def scrape_website(self, 
                      url: str, 
                      formats: List[str] = None,
                      save_files: bool = False,
                      max_display_chars: int = 1200) -> Optional[Dict[str, Any]]:
        """
        Scrape website with specified formats
        
        Args:
            url: Website URL to scrape
            formats: List of formats to extract (markdown, html, links, screenshot, etc.)
            save_files: Whether to save results to files
            max_display_chars: Maximum characters to display for each format
            
        Returns:
            Dict containing scraped data or None if failed
        """
        if formats is None:
            formats = ["markdown", "html", "links"]
        
        # Format and validate URL
        url = self.format_url(url)
        
        if not self.validate_url(url):
            print(f"{Fore.RED}❌ Invalid URL: {url}")
            return None
        
        print(f"{Fore.BLUE}🚀 Scraping: {Fore.WHITE}{url}")
        print(f"{Fore.YELLOW}📋 Requested formats: {', '.join(formats)}")
        
        try:
            # Prepare scrape options
            scrape_options = {
                'formats': formats
            }
            
            # Add additional options based on formats
            if 'screenshot' in formats:
                scrape_options['screenshot'] = True
            
            # Perform the scrape
            result = self.firecrawl.scrape(url, scrape_options)
            
            if not result or not result.get('success', True):
                error_msg = result.get('error', 'Unknown error occurred') if result else 'No response received'
                print(f"{Fore.RED}❌ Scraping failed: {error_msg}")
                return None
            
            # Extract data from result
            scraped_data = {}
            
            # Handle different format responses
            for format_type in formats:
                if format_type in result:
                    scraped_data[format_type] = result[format_type]
                elif format_type == 'markdown' and 'markdown' in result:
                    scraped_data[format_type] = result['markdown']
                elif format_type == 'html' and 'html' in result:
                    scraped_data[format_type] = result['html']
                elif format_type == 'links' and 'links' in result:
                    scraped_data[format_type] = result['links']
                elif format_type == 'screenshot' and 'screenshot' in result:
                    scraped_data[format_type] = result['screenshot']
            
            # Also include metadata if available
            if 'metadata' in result:
                scraped_data['metadata'] = result['metadata']
            
            print(f"{Fore.GREEN}✅ Successfully scraped {len(scraped_data)} format(s)")
            
            # Display results
            for format_type, content in scraped_data.items():
                if content:
                    if format_type == 'screenshot':
                        print(f"\n{Fore.CYAN}📷 Screenshot captured (base64 data)")
                    else:
                        self.print_section(format_type, content, max_display_chars)
            
            # Save to files if requested
            if save_files:
                self.save_to_file(scraped_data, url)
            
            return scraped_data
            
        except Exception as e:
            print(f"{Fore.RED}❌ Scraping failed with error: {e}")
            return None

def main():
    """Main function to run the interactive scraper"""
    print(f"{Fore.MAGENTA}🔥 Advanced Web Scraper with Firecrawl API{Style.RESET_ALL}")
    print(f"{Fore.CYAN}=" * 50)
    
    # Initialize scraper
    try:
        scraper = WebScraper()
    except Exception as e:
        print(f"{Fore.RED}Failed to initialize scraper: {e}")
        return
    
    while True:
        print(f"\n{Fore.YELLOW}Available formats:")
        print(f"  • markdown  - Clean markdown content")
        print(f"  • html      - Raw HTML source")
        print(f"  • links     - All links found on page")
        print(f"  • screenshot- Page screenshot")
        
        # Get URL from user
        url = input(f"\n{Fore.WHITE}Enter website URL (or 'quit' to exit): ").strip()
        
        if url.lower() in ['quit', 'exit', 'q']:
            print(f"{Fore.GREEN}👋 Goodbye!")
            break
        
        if not url:
            print(f"{Fore.RED}❌ Please enter a valid URL")
            continue
        
        # Get desired formats
        formats_input = input(f"{Fore.WHITE}Enter formats (comma-separated, or press Enter for default): ").strip()
        
        if formats_input:
            formats = [f.strip() for f in formats_input.split(',')]
        else:
            formats = ["markdown", "html", "links"]
        
        # Ask about saving files
        save_files = input(f"{Fore.WHITE}Save results to files? (y/N): ").strip().lower() == 'y'
        
        # Perform scraping
        result = scraper.scrape_website(url, formats, save_files)
        
        if result:
            print(f"\n{Fore.GREEN}✅ Scraping completed successfully!")
        else:
            print(f"\n{Fore.RED}❌ Scraping failed!")
        
        # Ask if user wants to continue
        continue_scraping = input(f"\n{Fore.WHITE}Scrape another website? (Y/n): ").strip().lower()
        if continue_scraping == 'n':
            print(f"{Fore.GREEN}👋 Goodbye!")
            break

if __name__ == "__main__":
    main()
