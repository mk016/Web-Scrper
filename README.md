# 🔥 Advanced Web Scraper with Firecrawl API

A powerful and user-friendly web scraper built with Python and the Firecrawl API. Supports multiple output formats, comprehensive error handling, and both interactive and programmatic usage.

## ✨ Features

- 🌐 **Universal Website Support**: Scrape any publicly accessible website
- 📝 **Multiple Formats**: Markdown, HTML, Links, Screenshots, and more
- 🎨 **Colored Output**: Beautiful terminal interface with colored output
- 💾 **File Export**: Save scraped data to files automatically
- 🛡️ **Error Handling**: Comprehensive error handling and validation
- ⚙️ **Flexible Configuration**: Environment variables and .env file support
- 🚀 **Interactive Mode**: User-friendly interactive scraping interface

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download the project
cd "Web Scrper"

# Install required packages
pip install -r requirements.txt
```

### 2. API Key Setup

Get your Firecrawl API key from [firecrawl.dev](https://www.firecrawl.dev/)

**Option A: Environment File (.env)**
```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your API key
FIRECRAWL_API_KEY=fc-your-actual-api-key-here
```

**Option B: Environment Variable**
```bash
export FIRECRAWL_API_KEY=fc-your-actual-api-key-here
```

### 3. Run the Scraper

**Interactive Mode (Recommended):**
```bash
python web_scraper.py
```

**Simple Mode (Based on your original prompt):**
```bash
python simple_scraper.py
```

## 📖 Usage Examples

### Interactive Mode
```bash
python web_scraper.py
```
The interactive mode will guide you through:
- Entering the website URL
- Selecting output formats
- Choosing whether to save files
- Displaying results with syntax highlighting

### Programmatic Usage

```python
from web_scraper import WebScraper

# Initialize scraper
scraper = WebScraper()  # Uses API key from environment

# Scrape a website
result = scraper.scrape_website(
    url="https://example.com",
    formats=["markdown", "html", "links"],
    save_files=True
)

if result:
    print("Scraping successful!")
    print(result['markdown'][:500])  # First 500 chars of markdown
```

### Simple Usage (Your Original Style)

```python
from simple_scraper import scrape_website

API_KEY = "fc-your-api-key"
URL = "https://example.com"

result = scrape_website(API_KEY, URL, formats=['markdown', 'html'])
```

## 🎯 Available Formats

| Format | Description | Use Case |
|--------|-------------|----------|
| `markdown` | Clean, structured markdown | Documentation, articles, blogs |
| `html` | Raw HTML source | Web development, full markup |
| `links` | All links found on page | SEO analysis, link discovery |
| `screenshot` | Page screenshot (base64) | Visual documentation, testing |
| `text` | Plain text content | Text analysis, NLP |
| `metadata` | Page metadata | SEO, social media info |

## 📁 Project Structure

```
Web Scrper/
├── web_scraper.py      # Advanced scraper with full features
├── simple_scraper.py   # Simple version (your original style)
├── config.py          # Configuration settings
├── requirements.txt   # Python dependencies
├── .env.example      # Environment variables template
├── README.md         # This file
└── scraped_data/     # Output directory (created automatically)
    ├── example_com_markdown.txt
    ├── example_com_html.txt
    ├── example_com_links.txt
    └── example_com_screenshot.png
```

## ⚙️ Configuration

### Environment Variables
- `FIRECRAWL_API_KEY`: Your Firecrawl API key (required)

### Configuration Options (config.py)
```python
DEFAULT_FORMATS = ["markdown", "html", "links"]
MAX_DISPLAY_CHARS = 1200
OUTPUT_DIR = "scraped_data"
SAVE_FILES_DEFAULT = False
```

## 🔧 Advanced Features

### Custom Format Selection
```python
# Scrape only specific formats
result = scraper.scrape_website(
    url="https://example.com",
    formats=["markdown", "screenshot"]
)
```

### File Output
```python
# Automatically save to files
result = scraper.scrape_website(
    url="https://example.com",
    formats=["markdown", "html", "links"],
    save_files=True  # Creates files in scraped_data/
)
```

### Error Handling
```python
try:
    result = scraper.scrape_website("https://example.com")
    if result:
        print("Success!")
    else:
        print("Failed to scrape")
except Exception as e:
    print(f"Error: {e}")
```

## 🐛 Troubleshooting

### Common Issues

**"API Key not found"**
- Make sure you've set the `FIRECRAWL_API_KEY` environment variable
- Check that your .env file is in the correct directory
- Verify your API key is valid at [firecrawl.dev](https://www.firecrawl.dev/)

**"Invalid URL"**
- Ensure the URL includes `http://` or `https://`
- Check that the website is publicly accessible
- Try the URL in your browser first

**"Scraping failed"**
- Some websites may block scraping (check robots.txt)
- The website might be temporarily unavailable
- Check your internet connection

**"Missing packages"**
- Run `pip install -r requirements.txt`
- Make sure you're using Python 3.7+

### Error Codes
The scraper provides detailed error messages. Common ones:
- `Invalid URL`: URL format is incorrect
- `API Error`: Issue with Firecrawl API (check your key/quota)
- `Network Error`: Connection issues
- `Permission Denied`: Website blocks scraping

## 📝 Requirements

- Python 3.7+
- Valid Firecrawl API key
- Internet connection
- Required packages (see requirements.txt)

## 🤝 Support

- **Firecrawl Documentation**: [docs.firecrawl.dev](https://docs.firecrawl.dev/)
- **API Reference**: [docs.firecrawl.dev/features/scrape](https://docs.firecrawl.dev/features/scrape)
- **Get API Key**: [firecrawl.dev](https://www.firecrawl.dev/)

## 📄 License

This project is open source and available under the MIT License.

## 🚀 Next Steps

1. Get your API key from [firecrawl.dev](https://www.firecrawl.dev/)
2. Run `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add your API key
4. Start scraping with `python web_scraper.py`

Happy scraping! 🎉
