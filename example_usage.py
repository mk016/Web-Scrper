#!/usr/bin/env python3
"""
Example usage scripts for the Web Scraper
"""

from web_scraper import WebScraper
import os

def example_basic_scraping():
    """Basic scraping example"""
    print("🔥 Example 1: Basic Website Scraping")
    
    # Initialize scraper (will use API key from environment)
    scraper = WebScraper()
    
    # Scrape a simple website
    url = "https://httpbin.org/html"
    result = scraper.scrape_website(
        url=url,
        formats=["markdown", "html"],
        save_files=False
    )
    
    if result:
        print(f"✅ Successfully scraped {len(result)} formats")
    else:
        print("❌ Scraping failed")

def example_multiple_formats():
    """Example with multiple output formats"""
    print("\n🔥 Example 2: Multiple Output Formats")
    
    scraper = WebScraper()
    
    # Scrape with all available formats
    url = "https://example.com"
    result = scraper.scrape_website(
        url=url,
        formats=["markdown", "html", "links", "metadata"],
        save_files=True,  # Save to files
        max_display_chars=500  # Shorter display
    )
    
    if result:
        print(f"✅ Scraped {len(result)} formats and saved to files")
        if 'links' in result:
            print(f"📎 Found {len(result['links'])} links")

def example_batch_scraping():
    """Example of scraping multiple URLs"""
    print("\n🔥 Example 3: Batch Scraping Multiple URLs")
    
    scraper = WebScraper()
    
    urls = [
        "https://httpbin.org/html",
        "https://example.com",
        "https://httpbin.org/json"
    ]
    
    results = {}
    for url in urls:
        print(f"\n📄 Scraping: {url}")
        result = scraper.scrape_website(
            url=url,
            formats=["markdown", "metadata"],
            save_files=False,
            max_display_chars=200
        )
        
        if result:
            results[url] = result
            print(f"✅ Success")
        else:
            print(f"❌ Failed")
    
    print(f"\n📊 Batch Results: {len(results)}/{len(urls)} successful")

def example_error_handling():
    """Example with error handling"""
    print("\n🔥 Example 4: Error Handling")
    
    try:
        scraper = WebScraper()
        
        # Try to scrape an invalid URL
        invalid_urls = [
            "not-a-url",
            "https://this-domain-does-not-exist-12345.com",
            "ftp://example.com"
        ]
        
        for url in invalid_urls:
            print(f"\n🔍 Testing: {url}")
            result = scraper.scrape_website(url, formats=["markdown"])
            
            if result:
                print("✅ Unexpected success!")
            else:
                print("❌ Failed as expected")
                
    except Exception as e:
        print(f"🚨 Exception caught: {e}")

def example_configuration():
    """Example showing configuration options"""
    print("\n🔥 Example 5: Configuration Options")
    
    # Example with manual API key (not recommended for production)
    api_key = os.getenv('FIRECRAWL_API_KEY')
    
    if api_key:
        scraper = WebScraper(api_key=api_key)
        
        # Custom configuration
        result = scraper.scrape_website(
            url="https://httpbin.org/html",
            formats=["markdown"],
            save_files=False,
            max_display_chars=100  # Very short display
        )
        
        if result:
            print("✅ Custom configuration works!")
    else:
        print("⚠️ No API key found in environment")

def main():
    """Run all examples"""
    print("🚀 Web Scraper - Example Usage Scripts")
    print("=" * 50)
    
    # Check if API key is available
    api_key = os.getenv('FIRECRAWL_API_KEY')
    if not api_key or api_key == 'fc-YOUR-API-KEY-HERE':
        print("❌ Please set your FIRECRAWL_API_KEY environment variable")
        print("💡 Copy .env.example to .env and add your API key")
        return
    
    try:
        # Run examples
        example_basic_scraping()
        example_multiple_formats()
        example_batch_scraping()
        example_error_handling()
        example_configuration()
        
        print("\n🎉 All examples completed!")
        
    except KeyboardInterrupt:
        print("\n⏹️ Examples interrupted by user")
    except Exception as e:
        print(f"\n🚨 Error running examples: {e}")

if __name__ == "__main__":
    main()
