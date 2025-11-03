#!/usr/bin/env python3
"""
AI Study Room Setup Script
Run this script to set up the application for the first time.
"""

import os
import sys
import subprocess

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def main():
    print("🚀 AI Study Room Setup")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists('manage.py'):
        print("❌ Error: manage.py not found. Please run this script from the project root directory.")
        sys.exit(1)
    
    # Install dependencies
    if not run_command("pip install -r requirements.txt", "Installing dependencies"):
        print("⚠️  Warning: Some dependencies might not have installed correctly.")
    
    # Run migrations
    if not run_command("python manage.py makemigrations", "Creating migrations"):
        print("❌ Failed to create migrations")
        sys.exit(1)
    
    if not run_command("python manage.py migrate", "Applying migrations"):
        print("❌ Failed to apply migrations")
        sys.exit(1)
    
    # Collect static files (for production)
    run_command("python manage.py collectstatic --noinput", "Collecting static files")
    
    print("\n🎉 Setup completed successfully!")
    print("\n📝 Next steps:")
    print("1. Update GEMINI_API_KEY in config/settings.py with your actual API key")
    print("2. Create a superuser: python manage.py createsuperuser")
    print("3. Start the server: python manage.py runserver")
    print("4. Visit http://127.0.0.1:8000 to access the application")
    print("\n🔗 Get your Gemini API key from: https://makersuite.google.com/app/apikey")

if __name__ == "__main__":
    main()