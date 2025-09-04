#!/usr/bin/env python3
"""
Simple and reliable scraper for oriparts.com - Gets ALL data and saves as data1.json
"""

import os
import json
import re
import time
from datetime import datetime
from urllib.parse import urljoin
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

def scrape_oriparts_complete():
    """Scrape ALL data from oriparts.com and save as data1.json"""
    
    api_key = os.getenv('FIRECRAWL_API_KEY')
    if not api_key:
        print(f"{Fore.RED}❌ No API key found in environment")
        return
    
    print(f"{Fore.MAGENTA}🔥 Complete Oriparts.com Data Scraper{Style.RESET_ALL}")
    print(f"{Fore.CYAN}Getting ALL data: car diagrams, parts, specifications, images{Style.RESET_ALL}")
    print(f"{Fore.CYAN}=" * 65)
    
    firecrawl = FirecrawlApp(api_key=api_key)
    
    # URLs to scrape comprehensively
    urls_to_scrape = [
        "https://oriparts.com/",    # Homepage
        "https://oriparts.com/76",  # Ashok Leyland
        "https://oriparts.com/61",  # Audi
        "https://oriparts.com/18",  # BMW
        "https://oriparts.com/51",  # Chevrolet
        "https://oriparts.com/55",  # Datsun
        "https://oriparts.com/41",  # Fiat
        "https://oriparts.com/42",  # Ford
        "https://oriparts.com/48",  # Honda
        "https://oriparts.com/8",   # Hyundai
        "https://oriparts.com/34",  # Isuzu
        "https://oriparts.com/67",  # Jeep
        "https://oriparts.com/74",  # Kia
        "https://oriparts.com/63",  # Lexus
        "https://oriparts.com/4",   # Mahindra
        "https://oriparts.com/7",   # Maruti Suzuki
        "https://oriparts.com/62",  # Mercedes-Benz
        "https://oriparts.com/36",  # Nissan
        "https://oriparts.com/35",  # Renault
        "https://oriparts.com/59",  # Skoda
        "https://oriparts.com/3",   # Tata
        "https://oriparts.com/68",  # Tata Commercial
        "https://oriparts.com/5",   # Toyota
        "https://oriparts.com/37",  # Volvo
        "https://oriparts.com/39",  # VW
        "https://oriparts.com/47",  # Honda (ALL+VIN)
    ]
    
    # Complete data structure
    data1 = {
        'scraping_info': {
            'timestamp': datetime.now().isoformat(),
            'website': 'https://oriparts.com/',
            'total_urls_scraped': 0,
            'scraper_version': 'data1_v1.0'
        },
        'all_pages_data': [],
        'consolidated_data': {
            'all_images': [],
            'car_diagrams': [],
            'parts_diagrams': [],
            'all_parts': [],
            'part_details': [],
            'specifications': {},
            'car_models': [],
            'prices': [],
            'technical_data': [],
            'all_links': []
        },
        'raw_content': []
    }
    
    for i, url in enumerate(urls_to_scrape, 1):
        print(f"\n{Fore.BLUE}[{i}/{len(urls_to_scrape)}] Scraping: {url}")
        
        try:
            result = firecrawl.scrape(url)
            
            if not result:
                print(f"{Fore.RED}❌ No data received for {url}")
                continue
            
            # Extract all data from this page
            page_data = {
                'url': url,
                'timestamp': datetime.now().isoformat(),
                'markdown': result.markdown if hasattr(result, 'markdown') else "",
                'html': result.html if hasattr(result, 'html') else "",
                'metadata': result.metadata_dict if hasattr(result, 'metadata_dict') else {},
            }
            
            # Add raw content
            data1['raw_content'].append({
                'url': url,
                'markdown': page_data['markdown'],
                'html': page_data['html']
            })
            
            markdown = page_data['markdown']
            if markdown:
                # Extract images (including diagrams)
                image_pattern = r'!\[.*?\]\((.*?)\)'
                images = re.findall(image_pattern, markdown)
                for img_url in images:
                    if img_url.startswith('http'):
                        data1['consolidated_data']['all_images'].append(img_url)
                        # Identify diagrams
                        if any(keyword in img_url.lower() for keyword in ['diagram', 'schema', 'technical', 'drawing']):
                            data1['consolidated_data']['car_diagrams'].append(img_url)
                        elif any(keyword in img_url.lower() for keyword in ['part', 'component', 'spare']):
                            data1['consolidated_data']['parts_diagrams'].append(img_url)
                    else:
                        full_img_url = urljoin(url, img_url)
                        data1['consolidated_data']['all_images'].append(full_img_url)
                
                # Extract links
                link_pattern = r'\[.*?\]\((.*?)\)'
                links = re.findall(link_pattern, markdown)
                for link in links:
                    if link.startswith('http'):
                        data1['consolidated_data']['all_links'].append(link)
                    else:
                        data1['consolidated_data']['all_links'].append(urljoin(url, link))
                
                # Extract part numbers (comprehensive)
                part_patterns = [
                    r'\b\d{4,10}\b',  # 4-10 digit numbers
                    r'\b[A-Z]{1,4}\d{2,8}\b',  # Letters + numbers
                    r'\b\d{1,4}[A-Z]{1,4}\d{1,8}\b',  # Numbers + letters + numbers
                    r'\b[A-Z]{2,5}-\d{2,8}\b',  # Letters-numbers
                    r'\bOEM[:\s]*([A-Z0-9\-]{4,})\b',  # OEM parts
                    r'\bPart[#\s]*([A-Z0-9\-]{4,})\b',  # Part numbers
                ]
                
                for pattern in part_patterns:
                    matches = re.findall(pattern, markdown, re.IGNORECASE)
                    data1['consolidated_data']['all_parts'].extend(matches)
                
                # Extract part details
                detail_patterns = [
                    r'([A-Z0-9\-]{4,})\s*[-–]\s*([^\n\r]{10,100})',  # Part - Description
                    r'([A-Z0-9\-]{4,})\s*:\s*([^\n\r]{10,100})',  # Part: Description
                ]
                
                for pattern in detail_patterns:
                    matches = re.findall(pattern, markdown, re.IGNORECASE)
                    for part_num, description in matches:
                        data1['consolidated_data']['part_details'].append({
                            'part_number': part_num.strip(),
                            'description': description.strip(),
                            'source_url': url
                        })
                
                # Extract specifications
                spec_pattern = r'([A-Za-z\s]{3,20}):\s*([^\n\r]{1,50})'
                specs = re.findall(spec_pattern, markdown, re.IGNORECASE)
                for key, value in specs:
                    key = key.strip()
                    value = value.strip()
                    if len(key) > 2 and len(value) > 1 and not key.isdigit():
                        data1['consolidated_data']['specifications'][f"{key}_{url.split('/')[-1]}"] = value
                
                # Extract car models
                model_patterns = [
                    r'([A-Z][a-z]+\s+[A-Z0-9][a-z0-9]*(?:\s+[A-Z0-9][a-z0-9]*)?)',
                    r'Model[s]?\s*:?\s*([A-Za-z0-9\s]{2,25})',
                ]
                
                for pattern in model_patterns:
                    matches = re.findall(pattern, markdown, re.IGNORECASE)
                    for match in matches:
                        if len(match.strip()) > 2:
                            data1['consolidated_data']['car_models'].append(match.strip())
                
                # Extract prices
                price_patterns = [
                    r'₹\s*([0-9,]+(?:\.\d{2})?)',
                    r'\$\s*([0-9,]+(?:\.\d{2})?)',
                    r'Price[:\s]*₹?\s*([0-9,]+(?:\.\d{2})?)',
                ]
                
                for pattern in price_patterns:
                    matches = re.findall(pattern, markdown, re.IGNORECASE)
                    data1['consolidated_data']['prices'].extend(matches)
                
                # Extract technical data
                tech_patterns = [
                    r'Technical[^:]*:([^\n]{10,100})',
                    r'Specification[^:]*:([^\n]{10,100})',
                    r'Details[^:]*:([^\n]{10,100})',
                ]
                
                for pattern in tech_patterns:
                    matches = re.findall(pattern, markdown, re.IGNORECASE)
                    data1['consolidated_data']['technical_data'].extend(matches)
            
            data1['all_pages_data'].append(page_data)
            data1['scraping_info']['total_urls_scraped'] += 1
            
            print(f"  ✅ Images: {len([img for img in data1['consolidated_data']['all_images'] if url in str(img)])}, "
                  f"Parts: {len([part for part in data1['consolidated_data']['all_parts'] if len(str(part)) > 3])}")
            
            # Small delay between requests
            time.sleep(0.5)
            
        except Exception as e:
            print(f"{Fore.RED}❌ Error scraping {url}: {str(e)[:60]}...")
            continue
    
    # Remove duplicates
    print(f"\n{Fore.YELLOW}🧹 Removing duplicates...")
    
    for key in data1['consolidated_data']:
        if isinstance(data1['consolidated_data'][key], list):
            data1['consolidated_data'][key] = list(set(data1['consolidated_data'][key]))
    
    # Add final statistics
    data1['final_statistics'] = {
        'total_pages_scraped': len(data1['all_pages_data']),
        'total_images': len(data1['consolidated_data']['all_images']),
        'car_diagrams': len(data1['consolidated_data']['car_diagrams']),
        'parts_diagrams': len(data1['consolidated_data']['parts_diagrams']),
        'total_parts': len(data1['consolidated_data']['all_parts']),
        'part_details': len(data1['consolidated_data']['part_details']),
        'specifications': len(data1['consolidated_data']['specifications']),
        'car_models': len(data1['consolidated_data']['car_models']),
        'prices_found': len(data1['consolidated_data']['prices']),
        'technical_data_entries': len(data1['consolidated_data']['technical_data']),
        'total_links': len(data1['consolidated_data']['all_links'])
    }
    
    # Save as data1.json
    output_dir = "scraped_data"
    os.makedirs(output_dir, exist_ok=True)
    
    data1_file = f"{output_dir}/data1.json"
    
    print(f"\n{Fore.GREEN}💾 Saving complete data as data1.json...")
    
    with open(data1_file, 'w', encoding='utf-8') as f:
        json.dump(data1, f, indent=2, ensure_ascii=False, default=str)
    
    print(f"{Fore.GREEN}✅ Complete data saved to: {data1_file}")
    
    # Show file size
    try:
        size = os.path.getsize(data1_file)
        size_mb = size / (1024 * 1024)
        print(f"{Fore.WHITE}📊 File size: {size_mb:.2f} MB")
    except:
        pass
    
    # Display comprehensive summary
    print(f"\n{Fore.CYAN}📊 COMPLETE DATA1 SUMMARY:")
    stats = data1['final_statistics']
    print(f"  • Pages scraped: {stats['total_pages_scraped']}")
    print(f"  • Total images: {stats['total_images']}")
    print(f"  • Car diagrams: {stats['car_diagrams']}")
    print(f"  • Parts diagrams: {stats['parts_diagrams']}")
    print(f"  • Parts found: {stats['total_parts']}")
    print(f"  • Part details: {stats['part_details']}")
    print(f"  • Specifications: {stats['specifications']}")
    print(f"  • Car models: {stats['car_models']}")
    print(f"  • Prices: {stats['prices_found']}")
    print(f"  • Technical data: {stats['technical_data_entries']}")
    print(f"  • Links: {stats['total_links']}")
    
    # Show samples
    if data1['consolidated_data']['all_parts']:
        print(f"\n{Fore.YELLOW}🔧 Sample Parts:")
        for i, part in enumerate(data1['consolidated_data']['all_parts'][:8], 1):
            if len(str(part)) >= 4:
                print(f"  {i}. {part}")
    
    if data1['consolidated_data']['part_details']:
        print(f"\n{Fore.YELLOW}📝 Sample Part Details:")
        for i, detail in enumerate(data1['consolidated_data']['part_details'][:3], 1):
            print(f"  {i}. {detail['part_number']} - {detail['description'][:40]}...")
    
    if data1['consolidated_data']['all_images']:
        print(f"\n{Fore.YELLOW}🖼️ Sample Images:")
        for i, img in enumerate(data1['consolidated_data']['all_images'][:5], 1):
            print(f"  {i}. {img}")
    
    print(f"\n{Fore.GREEN}🎉 COMPLETE! All oriparts.com data saved as data1.json")
    print(f"{Fore.WHITE}📁 File location: {data1_file}")
    
    return data1_file

if __name__ == "__main__":
    scrape_oriparts_complete()
