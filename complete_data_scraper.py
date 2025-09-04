#!/usr/bin/env python3
"""
Complete data scraper for oriparts.com - Gets EVERYTHING including car diagrams, parts, specifications
Saves as data1.json
"""

import os
import json
import re
import time
from datetime import datetime
from urllib.parse import urljoin, urlparse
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

class CompleteDataScraper:
    """Complete data scraper that gets EVERYTHING from oriparts.com"""
    
    def __init__(self):
        """Initialize the scraper"""
        self.api_key = os.getenv('FIRECRAWL_API_KEY')
        if not self.api_key:
            print(f"{Fore.RED}❌ No API key found in environment")
            exit(1)
        
        self.firecrawl = FirecrawlApp(api_key=self.api_key)
        print(f"{Fore.GREEN}✅ Complete Data Scraper initialized")
    
    def extract_all_data_from_page(self, content, url):
        """Extract ALL possible data from a page"""
        extracted = {
            'url': url,
            'images': [],
            'links': [],
            'parts': [],
            'diagrams': [],
            'specifications': {},
            'part_details': [],
            'car_models': [],
            'descriptions': [],
            'prices': [],
            'part_numbers': [],
            'technical_data': {}
        }
        
        if not content:
            return extracted
        
        # Extract all images (including diagrams)
        image_patterns = [
            r'!\[.*?\]\((.*?)\)',  # Markdown images
            r'<img[^>]+src=["\']([^"\']+)["\'][^>]*>',  # HTML img tags
            r'https?://[^\s<>"]+\.(jpg|jpeg|png|gif|svg|webp)',  # Direct image URLs
        ]
        
        for pattern in image_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                img_url = match if isinstance(match, str) else match[0]
                if img_url.startswith('http'):
                    extracted['images'].append(img_url)
                else:
                    extracted['images'].append(urljoin(url, img_url))
        
        # Separate diagrams (usually contain 'diagram', 'schema', 'drawing' in URL)
        for img in extracted['images']:
            if any(keyword in img.lower() for keyword in ['diagram', 'schema', 'drawing', 'blueprint', 'technical']):
                extracted['diagrams'].append(img)
        
        # Extract all links
        link_patterns = [
            r'\[.*?\]\((.*?)\)',  # Markdown links
            r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>',  # HTML anchor tags
            r'https?://oriparts\.com/[^\s<>"]+',  # Direct oriparts URLs
        ]
        
        for pattern in link_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                link_url = match if isinstance(match, str) else match[0]
                if link_url.startswith('http'):
                    extracted['links'].append(link_url)
                else:
                    extracted['links'].append(urljoin(url, link_url))
        
        # Extract part numbers (comprehensive patterns)
        part_patterns = [
            r'\b\d{4,12}\b',  # 4-12 digit numbers
            r'\b[A-Z]{1,4}\d{2,8}[A-Z]?\b',  # Letters + numbers
            r'\b\d{1,4}[A-Z]{1,4}\d{1,8}\b',  # Numbers + letters + numbers
            r'\b[A-Z]{2,6}-\d{2,8}\b',  # Letters-numbers
            r'\b\d{2,8}-[A-Z]{1,4}\b',  # Numbers-letters
            r'\b[A-Z]{1,3}\d{3,8}[A-Z]{0,3}\b',  # Mixed alphanumeric
            r'\bOEM\s*[:\-]?\s*([A-Z0-9\-]{4,})\b',  # OEM parts
            r'\bPart\s*[#\-]?\s*([A-Z0-9\-]{4,})\b',  # Part numbers
        ]
        
        for pattern in part_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            extracted['part_numbers'].extend(matches)
        
        # Extract part details and descriptions
        part_detail_patterns = [
            r'([A-Z0-9\-]{4,})\s*[-–]\s*([^\n\r]{10,100})',  # Part - Description
            r'([A-Z0-9\-]{4,})\s*:\s*([^\n\r]{10,100})',  # Part: Description
            r'Part\s*[#\-]?\s*([A-Z0-9\-]{4,})\s*[-–]\s*([^\n\r]{10,100})',  # Part # - Description
        ]
        
        for pattern in part_detail_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for part_num, description in matches:
                extracted['part_details'].append({
                    'part_number': part_num.strip(),
                    'description': description.strip()
                })
        
        # Extract prices
        price_patterns = [
            r'₹\s*([0-9,]+(?:\.\d{2})?)',  # Indian Rupees
            r'\$\s*([0-9,]+(?:\.\d{2})?)',  # Dollars
            r'Price[:\s]*₹?\s*([0-9,]+(?:\.\d{2})?)',  # Price: amount
            r'Cost[:\s]*₹?\s*([0-9,]+(?:\.\d{2})?)',  # Cost: amount
        ]
        
        for pattern in price_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            extracted['prices'].extend(matches)
        
        # Extract specifications and technical data
        spec_patterns = [
            r'([A-Za-z\s]{3,25}):\s*([^\n\r]{1,50})',  # Key: Value
            r'([A-Za-z\s]{3,25})\s*[-–]\s*([^\n\r]{1,50})',  # Key - Value
            r'Specification[s]?\s*:?\s*([^\n\r]{10,200})',  # Specifications
            r'Technical\s*Data\s*:?\s*([^\n\r]{10,200})',  # Technical Data
        ]
        
        for pattern in spec_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for key, value in matches:
                key = key.strip()
                value = value.strip()
                if len(key) > 2 and len(value) > 1 and not key.isdigit():
                    extracted['specifications'][key] = value
        
        # Extract car models
        model_patterns = [
            r'Model[s]?\s*:?\s*([A-Za-z0-9\s]{2,30})',  # Model: Name
            r'Vehicle[s]?\s*:?\s*([A-Za-z0-9\s]{2,30})',  # Vehicle: Name
            r'([A-Z][a-z]+\s+[A-Z0-9][a-z0-9]*(?:\s+[A-Z0-9][a-z0-9]*)?)',  # Car model patterns
        ]
        
        for pattern in model_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            extracted['car_models'].extend([match.strip() for match in matches if len(match.strip()) > 2])
        
        # Remove duplicates (only for simple types, not dicts)
        for key in extracted:
            if isinstance(extracted[key], list) and extracted[key]:
                if isinstance(extracted[key][0], (str, int, float)):
                    extracted[key] = list(set(extracted[key]))
                else:
                    # For complex types like dicts, remove duplicates differently
                    seen = []
                    unique_items = []
                    for item in extracted[key]:
                        if item not in seen:
                            seen.append(item)
                            unique_items.append(item)
                    extracted[key] = unique_items
        
        return extracted
    
    def scrape_complete_data(self):
        """Scrape complete data from oriparts.com - EVERYTHING"""
        print(f"{Fore.MAGENTA}🔥 Complete Data Scraper for oriparts.com{Style.RESET_ALL}")
        print(f"{Fore.CYAN}Getting ALL data: diagrams, parts, specifications, images, details{Style.RESET_ALL}")
        print(f"{Fore.CYAN}=" * 70)
        
        # Start with homepage to get all brand links
        print(f"{Fore.BLUE}🚀 Step 1: Getting all brand URLs from homepage...")
        
        try:
            homepage = self.firecrawl.scrape("https://oriparts.com/")
            if not homepage:
                print(f"{Fore.RED}❌ Could not access homepage")
                return
            
            homepage_data = self.extract_all_data_from_page(homepage.markdown, "https://oriparts.com/")
            
            # Get all brand URLs
            brand_urls = []
            for link in homepage_data['links']:
                if 'oriparts.com/' in link and link != "https://oriparts.com/":
                    brand_id = link.split('/')[-1]
                    if brand_id.isdigit():
                        brand_urls.append(link)
            
            print(f"{Fore.GREEN}✅ Found {len(brand_urls)} brand URLs")
            
            # Initialize complete data structure
            complete_data = {
                'scraping_info': {
                    'timestamp': datetime.now().isoformat(),
                    'total_brands': len(brand_urls),
                    'source_website': 'https://oriparts.com/',
                    'scraper_version': '1.0'
                },
                'homepage_data': homepage_data,
                'all_brands_data': [],
                'consolidated_data': {
                    'all_images': [],
                    'all_diagrams': [],
                    'all_parts': [],
                    'all_part_details': [],
                    'all_specifications': {},
                    'all_car_models': [],
                    'all_prices': [],
                    'all_links': []
                }
            }
            
            # Scrape each brand page
            print(f"\n{Fore.YELLOW}🚗 Step 2: Scraping all {len(brand_urls)} brand pages...")
            
            for i, brand_url in enumerate(brand_urls, 1):
                print(f"\n{Fore.CYAN}[{i}/{len(brand_urls)}] Scraping: {brand_url}")
                
                try:
                    brand_result = self.firecrawl.scrape(brand_url)
                    if brand_result:
                        brand_data = self.extract_all_data_from_page(brand_result.markdown, brand_url)
                        brand_data['html_content'] = brand_result.html if hasattr(brand_result, 'html') else ""
                        brand_data['metadata'] = brand_result.metadata_dict if hasattr(brand_result, 'metadata_dict') else {}
                        brand_data['raw_markdown'] = brand_result.markdown if hasattr(brand_result, 'markdown') else ""
                        
                        complete_data['all_brands_data'].append(brand_data)
                        
                        # Consolidate data
                        complete_data['consolidated_data']['all_images'].extend(brand_data['images'])
                        complete_data['consolidated_data']['all_diagrams'].extend(brand_data['diagrams'])
                        complete_data['consolidated_data']['all_parts'].extend(brand_data['part_numbers'])
                        complete_data['consolidated_data']['all_part_details'].extend(brand_data['part_details'])
                        complete_data['consolidated_data']['all_specifications'].update(brand_data['specifications'])
                        complete_data['consolidated_data']['all_car_models'].extend(brand_data['car_models'])
                        complete_data['consolidated_data']['all_prices'].extend(brand_data['prices'])
                        complete_data['consolidated_data']['all_links'].extend(brand_data['links'])
                        
                        print(f"  ✅ Images: {len(brand_data['images'])}, Parts: {len(brand_data['part_numbers'])}, Details: {len(brand_data['part_details'])}")
                        
                        # Scrape model pages from this brand (limit to 3 per brand for now)
                        model_links = [link for link in brand_data['links'] if 'oriparts.com/' in link and link != brand_url][:3]
                        
                        if model_links:
                            print(f"    📋 Found {len(model_links)} model pages, scraping first 3...")
                            for j, model_url in enumerate(model_links, 1):
                                try:
                                    print(f"      [{j}] Scraping model: {model_url}")
                                    model_result = self.firecrawl.scrape(model_url)
                                    if model_result:
                                        model_data = self.extract_all_data_from_page(model_result.markdown, model_url)
                                        brand_data['model_pages'] = brand_data.get('model_pages', [])
                                        brand_data['model_pages'].append(model_data)
                                        
                                        # Add model data to consolidated
                                        complete_data['consolidated_data']['all_images'].extend(model_data['images'])
                                        complete_data['consolidated_data']['all_diagrams'].extend(model_data['diagrams'])
                                        complete_data['consolidated_data']['all_parts'].extend(model_data['part_numbers'])
                                        complete_data['consolidated_data']['all_part_details'].extend(model_data['part_details'])
                                        
                                        print(f"        ✅ Model data: {len(model_data['images'])} images, {len(model_data['part_numbers'])} parts")
                                        
                                except Exception as e:
                                    print(f"        ❌ Error scraping model {model_url}: {str(e)[:50]}...")
                                
                                time.sleep(0.5)  # Small delay
                    
                except Exception as e:
                    print(f"  ❌ Error scraping brand {brand_url}: {str(e)[:50]}...")
                
                time.sleep(1)  # Delay between brands
            
            # Remove duplicates from consolidated data
            print(f"\n{Fore.YELLOW}🧹 Step 3: Cleaning and deduplicating data...")
            
            for key in complete_data['consolidated_data']:
                if isinstance(complete_data['consolidated_data'][key], list) and complete_data['consolidated_data'][key]:
                    if key == 'all_specifications':
                        continue  # Skip dict type
                    elif isinstance(complete_data['consolidated_data'][key][0], (str, int, float)):
                        complete_data['consolidated_data'][key] = list(set(complete_data['consolidated_data'][key]))
                    else:
                        # For complex types, remove duplicates carefully
                        seen = []
                        unique_items = []
                        for item in complete_data['consolidated_data'][key]:
                            if item not in seen:
                                seen.append(item)
                                unique_items.append(item)
                        complete_data['consolidated_data'][key] = unique_items
            
            # Add summary statistics
            complete_data['summary_statistics'] = {
                'total_pages_scraped': len(complete_data['all_brands_data']),
                'total_images': len(complete_data['consolidated_data']['all_images']),
                'total_diagrams': len(complete_data['consolidated_data']['all_diagrams']),
                'total_parts': len(complete_data['consolidated_data']['all_parts']),
                'total_part_details': len(complete_data['consolidated_data']['all_part_details']),
                'total_specifications': len(complete_data['consolidated_data']['all_specifications']),
                'total_car_models': len(complete_data['consolidated_data']['all_car_models']),
                'total_prices': len(complete_data['consolidated_data']['all_prices']),
                'total_links': len(complete_data['consolidated_data']['all_links'])
            }
            
            # Save as data1.json
            print(f"\n{Fore.GREEN}💾 Step 4: Saving complete data as data1.json...")
            
            output_dir = "scraped_data"
            os.makedirs(output_dir, exist_ok=True)
            
            data1_file = f"{output_dir}/data1.json"
            with open(data1_file, 'w', encoding='utf-8') as f:
                json.dump(complete_data, f, indent=2, ensure_ascii=False, default=str)
            
            print(f"{Fore.GREEN}✅ Complete data saved to: {data1_file}")
            
            # Show file size
            try:
                size = os.path.getsize(data1_file)
                size_mb = size / (1024 * 1024)
                print(f"{Fore.WHITE}📊 File size: {size_mb:.2f} MB")
            except:
                pass
            
            # Display comprehensive summary
            print(f"\n{Fore.CYAN}📊 COMPLETE DATA SUMMARY:")
            print(f"  • Total pages scraped: {complete_data['summary_statistics']['total_pages_scraped']}")
            print(f"  • Total images: {complete_data['summary_statistics']['total_images']}")
            print(f"  • Car diagrams: {complete_data['summary_statistics']['total_diagrams']}")
            print(f"  • Parts found: {complete_data['summary_statistics']['total_parts']}")
            print(f"  • Part details: {complete_data['summary_statistics']['total_part_details']}")
            print(f"  • Specifications: {complete_data['summary_statistics']['total_specifications']}")
            print(f"  • Car models: {complete_data['summary_statistics']['total_car_models']}")
            print(f"  • Prices: {complete_data['summary_statistics']['total_prices']}")
            print(f"  • Links: {complete_data['summary_statistics']['total_links']}")
            
            # Show samples
            if complete_data['consolidated_data']['all_parts']:
                print(f"\n{Fore.YELLOW}🔧 Sample Parts Found:")
                for i, part in enumerate(complete_data['consolidated_data']['all_parts'][:10], 1):
                    print(f"  {i}. {part}")
                if len(complete_data['consolidated_data']['all_parts']) > 10:
                    print(f"  ... and {len(complete_data['consolidated_data']['all_parts']) - 10} more")
            
            if complete_data['consolidated_data']['all_part_details']:
                print(f"\n{Fore.YELLOW}📝 Sample Part Details:")
                for i, detail in enumerate(complete_data['consolidated_data']['all_part_details'][:5], 1):
                    print(f"  {i}. {detail['part_number']} - {detail['description'][:50]}...")
                if len(complete_data['consolidated_data']['all_part_details']) > 5:
                    print(f"  ... and {len(complete_data['consolidated_data']['all_part_details']) - 5} more")
            
            print(f"\n{Fore.GREEN}🎉 COMPLETE DATA SCRAPING FINISHED!")
            print(f"{Fore.WHITE}📁 All data saved in: {data1_file}")
            
            return data1_file
            
        except Exception as e:
            print(f"{Fore.RED}❌ Major error during scraping: {e}")
            return None

def main():
    """Main function"""
    scraper = CompleteDataScraper()
    scraper.scrape_complete_data()

if __name__ == "__main__":
    main()
