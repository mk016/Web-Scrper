#!/usr/bin/env python3
"""
Enhanced scraper for oriparts.com - extracts images, links, and all data separately
"""

import os
import json
import re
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

def extract_images_from_markdown(markdown_content, base_url):
    """Extract all image URLs from markdown content"""
    # Pattern to match markdown images: ![alt](url)
    image_pattern = r'!\[.*?\]\((.*?)\)'
    images = re.findall(image_pattern, markdown_content)
    
    # Convert relative URLs to absolute
    absolute_images = []
    for img_url in images:
        if img_url.startswith('http'):
            absolute_images.append(img_url)
        else:
            absolute_images.append(urljoin(base_url, img_url))
    
    return absolute_images

def extract_links_from_markdown(markdown_content, base_url):
    """Extract all links from markdown content"""
    # Pattern to match markdown links: [text](url)
    link_pattern = r'\[.*?\]\((.*?)\)'
    links = re.findall(link_pattern, markdown_content)
    
    # Convert relative URLs to absolute
    absolute_links = []
    for link in links:
        if link.startswith('http'):
            absolute_links.append(link)
        else:
            absolute_links.append(urljoin(base_url, link))
    
    return absolute_links

def extract_car_brands(markdown_content):
    """Extract car brand information from the markdown"""
    # Pattern to match car brand sections
    brand_pattern = r'\[!\[.*?\]\((.*?)\)\\\\\n\\\\\n(.*?)\]\((.*?)\)'
    brands = re.findall(brand_pattern, markdown_content, re.MULTILINE)
    
    car_brands = []
    for logo_url, brand_name, brand_url in brands:
        car_brands.append({
            'name': brand_name.strip(),
            'logo_url': logo_url,
            'brand_url': brand_url,
            'logo_filename': os.path.basename(urlparse(logo_url).path)
        })
    
    return car_brands

def scrape_oriparts_enhanced():
    """Enhanced scraping of oriparts.com with detailed extraction"""
    
    # Get API key
    api_key = os.getenv('FIRECRAWL_API_KEY')
    if not api_key:
        print(f"{Fore.RED}❌ No API key found in environment")
        return
    
    print(f"{Fore.MAGENTA}🔥 Enhanced Scraping of oriparts.com{Style.RESET_ALL}")
    print(f"{Fore.CYAN}Extracting images, links, and car brand data{Style.RESET_ALL}")
    print(f"{Fore.CYAN}=" * 60)
    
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
        
        # Get markdown content
        markdown_content = result.markdown if hasattr(result, 'markdown') else ""
        
        # Extract structured data
        print(f"{Fore.YELLOW}📊 Extracting structured data...")
        
        # Extract images
        images = extract_images_from_markdown(markdown_content, url)
        print(f"{Fore.CYAN}🖼️ Found {len(images)} images")
        
        # Extract links
        links = extract_links_from_markdown(markdown_content, url)
        print(f"{Fore.CYAN}🔗 Found {len(links)} links")
        
        # Extract car brands
        car_brands = extract_car_brands(markdown_content)
        print(f"{Fore.CYAN}🚗 Found {len(car_brands)} car brands")
        
        # Create comprehensive data structure
        scraped_data = {
            'url': url,
            'timestamp': datetime.now().isoformat(),
            'website': 'oriparts.com',
            'summary': {
                'total_images': len(images),
                'total_links': len(links),
                'total_car_brands': len(car_brands),
                'markdown_length': len(markdown_content)
            },
            'raw_data': {
                'markdown': markdown_content,
                'html': result.html if hasattr(result, 'html') else None,
                'metadata': result.metadata_dict if hasattr(result, 'metadata_dict') else None
            },
            'extracted_data': {
                'images': images,
                'links': links,
                'car_brands': car_brands
            }
        }
        
        # Create output directory
        output_dir = "scraped_data"
        os.makedirs(output_dir, exist_ok=True)
        
        # Save comprehensive JSON
        filename = f"{output_dir}/oriparts_enhanced_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(scraped_data, f, indent=2, ensure_ascii=False, default=str)
        
        print(f"\n{Fore.GREEN}💾 Enhanced data saved to: {filename}")
        
        # Show file size
        try:
            size = os.path.getsize(filename)
            size_mb = size / (1024 * 1024)
            print(f"{Fore.WHITE}📊 File size: {size_mb:.2f} MB")
        except:
            pass
        
        # Display detailed summary
        print(f"\n{Fore.CYAN}📊 Detailed Summary:")
        print(f"  • Total Images: {len(images)}")
        print(f"  • Total Links: {len(links)}")
        print(f"  • Car Brands: {len(car_brands)}")
        print(f"  • Markdown Content: {len(markdown_content)} characters")
        
        # Show car brands
        print(f"\n{Fore.YELLOW}🚗 Car Brands Found:")
        for i, brand in enumerate(car_brands[:10], 1):  # Show first 10
            print(f"  {i}. {brand['name']} - {brand['logo_url']}")
        
        if len(car_brands) > 10:
            print(f"  ... and {len(car_brands) - 10} more brands")
        
        # Show sample images
        print(f"\n{Fore.YELLOW}🖼️ Sample Images:")
        for i, img_url in enumerate(images[:5], 1):  # Show first 5
            print(f"  {i}. {img_url}")
        
        if len(images) > 5:
            print(f"  ... and {len(images) - 5} more images")
        
        # Create separate files for different data types
        print(f"\n{Fore.BLUE}📁 Creating separate data files...")
        
        # Save car brands separately
        brands_file = f"{output_dir}/oriparts_car_brands_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(brands_file, 'w', encoding='utf-8') as f:
            json.dump(car_brands, f, indent=2, ensure_ascii=False)
        print(f"  ✅ Car brands saved to: {brands_file}")
        
        # Save images list separately
        images_file = f"{output_dir}/oriparts_images_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(images_file, 'w', encoding='utf-8') as f:
            json.dump(images, f, indent=2, ensure_ascii=False)
        print(f"  ✅ Images list saved to: {images_file}")
        
        # Save links separately
        links_file = f"{output_dir}/oriparts_links_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(links_file, 'w', encoding='utf-8') as f:
            json.dump(links, f, indent=2, ensure_ascii=False)
        print(f"  ✅ Links saved to: {links_file}")
        
        print(f"\n{Fore.GREEN}🎉 Complete! All oriparts.com data extracted and saved")
        print(f"{Fore.WHITE}📁 Check the 'scraped_data' folder for all files")
        
        return filename
        
    except Exception as e:
        print(f"{Fore.RED}❌ Error: {e}")
        return None

if __name__ == "__main__":
    scrape_oriparts_enhanced()
