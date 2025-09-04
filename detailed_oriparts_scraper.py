#!/usr/bin/env python3
"""
Detailed scraper for oriparts.com - Gets detailed car and parts information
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

def scrape_detailed_oriparts():
    """Scrape detailed data from oriparts.com including parts and specifications"""
    
    api_key = os.getenv('FIRECRAWL_API_KEY')
    if not api_key:
        print(f"{Fore.RED}❌ No API key found in environment")
        return
    
    print(f"{Fore.MAGENTA}🔥 Detailed Oriparts.com Scraper{Style.RESET_ALL}")
    print(f"{Fore.CYAN}Getting detailed car data, parts, specifications, and images{Style.RESET_ALL}")
    print(f"{Fore.CYAN}=" * 60)
    
    firecrawl = FirecrawlApp(api_key=api_key)
    
    # URLs to scrape for detailed data
    urls_to_scrape = [
        "https://oriparts.com/",  # Homepage
        "https://oriparts.com/76",  # Ashok Leyland
        "https://oriparts.com/61",  # Audi
        "https://oriparts.com/18",  # BMW
        "https://oriparts.com/51",  # Chevrolet
        "https://oriparts.com/48",  # Honda
        "https://oriparts.com/8",   # Hyundai
        "https://oriparts.com/4",   # Mahindra
        "https://oriparts.com/7",   # Maruti Suzuki
        "https://oriparts.com/3",   # Tata
        "https://oriparts.com/5",   # Toyota
    ]
    
    all_data = {
        'timestamp': datetime.now().isoformat(),
        'scraped_pages': [],
        'all_images': [],
        'all_links': [],
        'parts_data': [],
        'car_specifications': []
    }
    
    for i, url in enumerate(urls_to_scrape, 1):
        print(f"\n{Fore.BLUE}[{i}/{len(urls_to_scrape)}] Scraping: {url}")
        
        try:
            result = firecrawl.scrape(url)
            
            if not result:
                print(f"{Fore.RED}❌ No data received for {url}")
                continue
            
            # Extract data
            page_data = {
                'url': url,
                'timestamp': datetime.now().isoformat(),
                'markdown': result.markdown if hasattr(result, 'markdown') else "",
                'html': result.html if hasattr(result, 'html') else "",
                'metadata': result.metadata_dict if hasattr(result, 'metadata_dict') else {},
                'images': [],
                'links': [],
                'extracted_parts': [],
                'extracted_specs': {}
            }
            
            # Extract images and links
            if page_data['markdown']:
                # Extract images
                image_pattern = r'!\[.*?\]\((.*?)\)'
                images = re.findall(image_pattern, page_data['markdown'])
                for img_url in images:
                    if img_url.startswith('http'):
                        page_data['images'].append(img_url)
                    else:
                        page_data['images'].append(urljoin(url, img_url))
                
                # Extract links
                link_pattern = r'\[.*?\]\((.*?)\)'
                links = re.findall(link_pattern, page_data['markdown'])
                for link in links:
                    if link.startswith('http'):
                        page_data['links'].append(link)
                    else:
                        page_data['links'].append(urljoin(url, link))
                
                # Extract parts data (various formats)
                parts_patterns = [
                    r'\b\d{4,}\b',  # 4+ digit numbers
                    r'\b[A-Z]{2,}\d{2,}\b',  # Letters + numbers
                    r'\b[A-Z]+\d+[A-Z]*\b',  # Mixed alphanumeric
                    r'\b\d+[A-Z]+\d*\b'  # Numbers + letters
                ]
                
                for pattern in parts_patterns:
                    matches = re.findall(pattern, page_data['markdown'])
                    page_data['extracted_parts'].extend(matches)
                
                # Remove duplicates and filter
                page_data['extracted_parts'] = list(set([
                    part for part in page_data['extracted_parts'] 
                    if len(part) >= 4 and not part.isdigit() or len(part) >= 6
                ]))
                
                # Extract specifications
                spec_pattern = r'([A-Za-z\s]{3,}):\s*([^\n\r]+)'
                specs = re.findall(spec_pattern, page_data['markdown'])
                
                for key, value in specs:
                    if len(key.strip()) > 2 and len(value.strip()) > 1:
                        page_data['extracted_specs'][key.strip()] = value.strip()
            
            all_data['scraped_pages'].append(page_data)
            all_data['all_images'].extend(page_data['images'])
            all_data['all_links'].extend(page_data['links'])
            all_data['parts_data'].extend(page_data['extracted_parts'])
            
            print(f"  ✅ Images: {len(page_data['images'])}, Links: {len(page_data['links'])}, Parts: {len(page_data['extracted_parts'])}")
            
            # Add delay
            time.sleep(1)
            
        except Exception as e:
            print(f"{Fore.RED}❌ Error scraping {url}: {e}")
            continue
    
    # Remove duplicates
    all_data['all_images'] = list(set(all_data['all_images']))
    all_data['all_links'] = list(set(all_data['all_links']))
    all_data['parts_data'] = list(set(all_data['parts_data']))
    
    # Save data
    output_dir = "scraped_data"
    os.makedirs(output_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # Save complete detailed data
    detailed_file = f"{output_dir}/oriparts_detailed_data_{timestamp}.json"
    with open(detailed_file, 'w', encoding='utf-8') as f:
        json.dump(all_data, f, indent=2, ensure_ascii=False, default=str)
    
    print(f"\n{Fore.GREEN}💾 Detailed data saved to: {detailed_file}")
    
    # Save individual components
    parts_file = f"{output_dir}/oriparts_parts_list_{timestamp}.json"
    with open(parts_file, 'w', encoding='utf-8') as f:
        json.dump(all_data['parts_data'], f, indent=2, ensure_ascii=False)
    print(f"  ✅ Parts list saved to: {parts_file}")
    
    images_file = f"{output_dir}/oriparts_all_images_detailed_{timestamp}.json"
    with open(images_file, 'w', encoding='utf-8') as f:
        json.dump(all_data['all_images'], f, indent=2, ensure_ascii=False)
    print(f"  ✅ All images saved to: {images_file}")
    
    links_file = f"{output_dir}/oriparts_all_links_{timestamp}.json"
    with open(links_file, 'w', encoding='utf-8') as f:
        json.dump(all_data['all_links'], f, indent=2, ensure_ascii=False)
    print(f"  ✅ All links saved to: {links_file}")
    
    # Show summary
    print(f"\n{Fore.CYAN}📊 Detailed Scraping Summary:")
    print(f"  • Pages scraped: {len(all_data['scraped_pages'])}")
    print(f"  • Total images: {len(all_data['all_images'])}")
    print(f"  • Total links: {len(all_data['all_links'])}")
    print(f"  • Parts found: {len(all_data['parts_data'])}")
    
    # Show sample parts
    if all_data['parts_data']:
        print(f"\n{Fore.YELLOW}🔧 Sample Parts Found:")
        for i, part in enumerate(all_data['parts_data'][:10], 1):
            print(f"  {i}. {part}")
        if len(all_data['parts_data']) > 10:
            print(f"  ... and {len(all_data['parts_data']) - 10} more parts")
    
    # Show sample images
    if all_data['all_images']:
        print(f"\n{Fore.YELLOW}🖼️ Sample Images:")
        for i, img in enumerate(all_data['all_images'][:5], 1):
            print(f"  {i}. {img}")
        if len(all_data['all_images']) > 5:
            print(f"  ... and {len(all_data['all_images']) - 5} more images")
    
    # Show file size
    try:
        size = os.path.getsize(detailed_file)
        size_mb = size / (1024 * 1024)
        print(f"\n{Fore.WHITE}📊 Complete data file size: {size_mb:.2f} MB")
    except:
        pass
    
    print(f"\n{Fore.GREEN}🎉 Detailed scraping completed!")
    return detailed_file

if __name__ == "__main__":
    scrape_detailed_oriparts()
