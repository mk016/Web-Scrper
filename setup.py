#!/usr/bin/env python3
"""
Setup script for Web Scraper
Installs dependencies and sets up the environment
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a shell command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        if e.stdout:
            print(f"STDOUT: {e.stdout}")
        if e.stderr:
            print(f"STDERR: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print(f"❌ Python 3.7+ required. Current version: {version.major}.{version.minor}")
        return False
    
    print(f"✅ Python version {version.major}.{version.minor}.{version.micro} is compatible")
    return True

def install_requirements():
    """Install Python requirements"""
    requirements_file = Path("requirements.txt")
    
    if not requirements_file.exists():
        print("❌ requirements.txt not found")
        return False
    
    # Upgrade pip first
    if not run_command(f"{sys.executable} -m pip install --upgrade pip", "Upgrading pip"):
        print("⚠️ Failed to upgrade pip, continuing anyway...")
    
    # Install requirements
    return run_command(
        f"{sys.executable} -m pip install -r requirements.txt",
        "Installing requirements"
    )

def setup_env_file():
    """Set up environment file"""
    env_example = Path(".env.example")
    env_file = Path(".env")
    
    if not env_example.exists():
        print("❌ .env.example file not found")
        return False
    
    if env_file.exists():
        print("⚠️ .env file already exists, skipping creation")
        return True
    
    try:
        # Copy .env.example to .env
        with open(env_example, 'r') as source:
            content = source.read()
        
        with open(env_file, 'w') as target:
            target.write(content)
        
        print("✅ Created .env file from .env.example")
        print("📝 Please edit .env and add your Firecrawl API key")
        return True
        
    except Exception as e:
        print(f"❌ Failed to create .env file: {e}")
        return False

def test_installation():
    """Test if installation was successful"""
    print("\n🧪 Testing installation...")
    
    try:
        # Test imports
        from firecrawl import FirecrawlApp
        from colorama import Fore, Style
        from dotenv import load_dotenv
        
        print("✅ All packages imported successfully")
        
        # Test API key loading
        load_dotenv()
        api_key = os.getenv('FIRECRAWL_API_KEY')
        
        if api_key and api_key != 'fc-YOUR-API-KEY-HERE':
            print("✅ API key found in environment")
        else:
            print("⚠️ API key not set - please add it to .env file")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import test failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Installation test failed: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 Web Scraper Setup")
    print("=" * 40)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install requirements
    if not install_requirements():
        print("❌ Setup failed during requirements installation")
        sys.exit(1)
    
    # Setup environment file
    if not setup_env_file():
        print("❌ Setup failed during .env file creation")
        sys.exit(1)
    
    # Test installation
    if not test_installation():
        print("❌ Setup completed but tests failed")
        sys.exit(1)
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Edit .env file and add your Firecrawl API key")
    print("   Get your key from: https://www.firecrawl.dev/")
    print("2. Run the scraper: python web_scraper.py")
    print("3. Or try examples: python example_usage.py")
    print("\n💡 For help, see README.md")

if __name__ == "__main__":
    main()
