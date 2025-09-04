
#!/usr/bin/env python3
"""
Comprehensive scraper for oriparts.com - Gets ALL data including car details, parts, specifications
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

class ComprehensiveOripartsScraper:
    """Comprehensive scraper for oriparts.com that gets ALL data"""
    
    def __init__(self):
        """Initialize the scraper"""
        self.api_key = os.getenv('FIRECRAWL_API_KEY')
        if not self.api_key:
            print(f"{Fore.RED}❌ No API key found in environment")
            exit(1)
        
        self.firecrawl = FirecrawlApp(api_key=self.api_key)
        self.scraped_data = {
            'base_url': 'https://oriparts.com/',
            'timestamp': datetime.now().isoformat(),
            'car_brands': [],
            'car_models': [],
            'parts_data': [],
            'images': [],
            'all_pages': []
        }
        
        print(f"{Fore.GREEN}✅ Comprehensive Oriparts Scraper initialized")
    
    def scrape_page(self, url, page_type="unknown"):
        """Scrape a single page and return structured data"""
        try:
            print(f"{Fore.BLUE}🔍 Scraping: {url} ({page_type})")
            result = self.firecrawl.scrape(url)
            
            if not result:
                return None
            
            page_data = {
                'url': url,
                'page_type': page_type,
                'timestamp': datetime.now().isoformat(),
                'markdown': result.markdown if hasattr(result, 'markdown') else "",
                'html': result.html if hasattr(result, 'html') else "",
                'metadata': result.metadata_dict if hasattr(result, 'metadata_dict') else {},
                'images': [],
                'links': [],
                'extracted_data': {}
            }
            
            # Extract images and links from markdown
            if page_data['markdown']:
                page_data['images'] = self.extract_images_from_markdown(page_data['markdown'], url)
                page_data['links'] = self.extract_links_from_markdown(page_data['markdown'], url)
                
                # Extract specific data based on page type
                if page_type == "brand_page":
                    page_data['extracted_data'] = self.extract_brand_data(page_data['markdown'])
                elif page_type == "model_page":
                    page_data['extracted_data'] = self.extract_model_data(page_data['markdown'])
                elif page_type == "parts_page":
                    page_data['extracted_data'] = self.extract_parts_data(page_data['markdown'])
            
            return page_data
            
        except Exception as e:
            print(f"{Fore.RED}❌ Error scraping {url}: {e}")
            return None
    
    def extract_images_from_markdown(self, markdown_content, base_url):
        """Extract all image URLs from markdown content"""
        image_pattern = r'!\[.*?\]\((.*?)\)'
        images = re.findall(image_pattern, markdown_content)
        
        absolute_images = []
        for img_url in images:
            if img_url.startswith('http'):
                absolute_images.append(img_url)
            else:
                absolute_images.append(urljoin(base_url, img_url))
        
        return absolute_images
    
    def extract_links_from_markdown(self, markdown_content, base_url):
        """Extract all links from markdown content"""
        link_pattern = r'\[.*?\]\((.*?)\)'
        links = re.findall(link_pattern, markdown_content)
        
        absolute_links = []
        for link in links:
            if link.startswith('http'):
                absolute_links.append(link)
            else:
                absolute_links.append(urljoin(base_url, link))
        
        return absolute_links
    
    def extract_brand_data(self, markdown_content):
        """Extract car brand data from markdown"""
        # Look for car models in the brand page
        model_pattern = r'\[(.*?)\]\((.*?)\)'
        models = re.findall(model_pattern, markdown_content)
        
        brand_data = {
            'models': [],
            'total_models': len(models)
        }
        
        for model_name, model_url in models:
            if 'oriparts.com' in model_url and model_name.strip():
                brand_data['models'].append({
                    'name': model_name.strip(),
                    'url': model_url
                })
        
        return brand_data
    
    def extract_model_data(self, markdown_content):
        """Extract car model data including parts and specifications"""
        model_data = {
            'parts': [],
            'specifications': {},
            'images': []
        }
        
        # Extract parts information
        parts_pattern = r'(\d{4,})|([A-Z]{2,}\d{2,})|([A-Z]+\d+[A-Z]*)'
        parts = re.findall(parts_pattern, markdown_content)
        
        for part in parts:
            part_number = ''.join(part).strip()
            if part_number and len(part_number) >= 4:
                model_data['parts'].append(part_number)
        
        # Extract specifications (look for key-value pairs)
        spec_pattern = r'([A-Za-z\s]+):\s*([^\n]+)'
        specs = re.findall(spec_pattern, markdown_content)
        
        for key, value in specs:
            if len(key.strip()) > 2 and len(value.strip()) > 1:
                model_data['specifications'][key.strip()] = value.strip()
        
        return model_data
    
    def extract_parts_data(self, markdown_content):
        """Extract detailed parts data"""
        parts_data = {
            'part_numbers': [],
            'descriptions': [],
            'prices': [],
            'images': []
        }
        
        # Extract part numbers (various formats)
        part_number_patterns = [
            r'\b\d{4,}\b',  # 4+ digit numbers
            r'\b[A-Z]{2,}\d{2,}\b',  # Letters followed by numbers
            r'\b[A-Z]+\d+[A-Z]*\b',  # Mixed alphanumeric
            r'\b\d+[A-Z]+\d*\b'  # Numbers followed by letters
        ]
        
        for pattern in part_number_patterns:
            matches = re.findall(pattern, markdown_content)
            parts_data['part_numbers'].extend(matches)
        
        # Remove duplicates
        parts_data['part_numbers'] = list(set(parts_data['part_numbers']))
        
        # Extract descriptions (look for text after part numbers)
        desc_pattern = r'(\d{4,}|[A-Z]{2,}\d{2,})\s*[-–]\s*([^\n]+)'
        descriptions = re.findall(desc_pattern, markdown_content)
        
        for part_num, desc in descriptions:
            parts_data['descriptions'].append({
                'part_number': part_num,
                'description': desc.strip()
            })
        
        return parts_data
    
    def get_all_brand_urls(self):
        """Get all car brand URLs from the homepage"""
        print(f"{Fore.YELLOW}📋 Getting all car brand URLs...")
        
        homepage_data = self.scrape_page("https://oriparts.com/", "homepage")
        if not homepage_data:
            return []
        
        brand_urls = []
        for link in homepage_data['links']:
            if 'oriparts.com/' in link and link != "https://oriparts.com/":
                # Extract brand ID from URL
                brand_id = link.split('/')[-1]
                if brand_id.isdigit():
                    brand_urls.append({
                        'url': link,
                        'brand_id': brand_id
                    })
        
        print(f"{Fore.GREEN}✅ Found {len(brand_urls)} car brand URLs")
        return brand_urls
    
    def scrape_all_data(self):
        """Main method to scrape all data from oriparts.com"""
        print(f"{Fore.MAGENTA}🔥 Comprehensive Oriparts.com Scraper{Style.RESET_ALL}")
        print(f"{Fore.CYAN}Getting ALL data: brands, models, parts, specifications, images{Style.RESET_ALL}")
        print(f"{Fore.CYAN}=" * 70)
        
        # Step 1: Get all brand URLs
        brand_urls = self.get_all_brand_urls()
        
        if not brand_urls:
            print(f"{Fore.RED}❌ No brand URLs found")
            return
        
        # Step 2: Scrape each brand page
        print(f"\n{Fore.YELLOW}🚗 Scraping {len(brand_urls)} car brand pages...")
        
        for i, brand_info in enumerate(brand_urls, 1):
            print(f"\n{Fore.CYAN}[{i}/{len(brand_urls)}] Processing brand: {brand_info['url']}")
            
            brand_data = self.scrape_page(brand_info['url'], "brand_page")
            if brand_data:
                self.scraped_data['car_brands'].append(brand_data)
                self.scraped_data['all_pages'].append(brand_data)
                
                # Extract brand name from URL or content
                brand_name = f"Brand_{brand_info['brand_id']}"
                if brand_data['markdown']:
                    # Try to extract brand name from markdown
                    title_match = re.search(r'#\s*(.+?)(?:\n|$)', brand_data['markdown'])
                    if title_match:
                        brand_name = title_match.group(1).strip()
                
                print(f"  ✅ Brand: {brand_name} - {len(brand_data['images'])} images, {len(brand_data['links'])} links")
                
                # Step 3: Scrape model pages for this brand
                if brand_data['extracted_data'].get('models'):
                    print(f"  📋 Found {len(brand_data['extracted_data']['models'])} models for {brand_name}")
                    
                    for j, model in enumerate(brand_data['extracted_data']['models'][:5], 1):  # Limit to 5 models per brand
                        print(f"    [{j}] Scraping model: {model['name']}")
                        
                        model_data = self.scrape_page(model['url'], "model_page")
                        if model_data:
                            model_data['brand_name'] = brand_name
                            self.scraped_data['car_models'].append(model_data)
                            self.scraped_data['all_pages'].append(model_data)
                            
                            print(f"      ✅ Model: {model['name']} - {len(model_data['extracted_data'].get('parts', []))} parts found")
            
            # Add delay to avoid overwhelming the server
            time.sleep(1)
        
        # Step 4: Save all data
        self.save_comprehensive_data()
        
        return self.scraped_data
    
    def save_comprehensive_data(self):
        """Save all scraped data to files"""
        output_dir = "scraped_data"
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save complete data
        complete_file = f"{output_dir}/oriparts_complete_data_{timestamp}.json"
        with open(complete_file, 'w', encoding='utf-8') as f:
            json.dump(self.scraped_data, f, indent=2, ensure_ascii=False, default=str)
        
        print(f"\n{Fore.GREEN}💾 Complete data saved to: {complete_file}")
        
        # Save individual components
        if self.scraped_data['car_brands']:
            brands_file = f"{output_dir}/oriparts_all_brands_{timestamp}.json"
            with open(brands_file, 'w', encoding='utf-8') as f:
                json.dump(self.scraped_data['car_brands'], f, indent=2, ensure_ascii=False, default=str)
            print(f"  ✅ All brands saved to: {brands_file}")
        
        if self.scraped_data['car_models']:
            models_file = f"{output_dir}/oriparts_all_models_{timestamp}.json"
            with open(models_file, 'w', encoding='utf-8') as f:
                json.dump(self.scraped_data['car_models'], f, indent=2, ensure_ascii=False, default=str)
            print(f"  ✅ All models saved to: {models_file}")
        
        # Collect all images
        all_images = []
        for page in self.scraped_data['all_pages']:
            all_images.extend(page.get('images', []))
        
        if all_images:
            images_file = f"{output_dir}/oriparts_all_images_{timestamp}.json"
            with open(images_file, 'w', encoding='utf-8') as f:
                json.dump(list(set(all_images)), f, indent=2, ensure_ascii=False)
            print(f"  ✅ All images saved to: {images_file}")
        
        # Show summary
        print(f"\n{Fore.CYAN}📊 Final Summary:")
        print(f"  • Total pages scraped: {len(self.scraped_data['all_pages'])}")
        print(f"  • Car brands: {len(self.scraped_data['car_brands'])}")
        print(f"  • Car models: {len(self.scraped_data['car_models'])}")
        print(f"  • Total images: {len(set(all_images))}")
        
        # Show file size
        try:
            size = os.path.getsize(complete_file)
            size_mb = size / (1024 * 1024)
            print(f"  • Complete data file size: {size_mb:.2f} MB")
        except:
            pass

def main():
    """Main function"""
    scraper = ComprehensiveOripartsScraper()
    scraper.scrape_all_data()

if __name__ == "__main__":
    main()
