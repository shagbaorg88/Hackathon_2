#!/usr/bin/env python3
"""
Setup script for AI Flashcard Generator
This script helps initialize the application and database.
"""

import os
import sys
import subprocess
import mysql.connector
from mysql.connector import Error

def print_banner():
    """Print application banner"""
    print("=" * 60)
    print("🎓 AI Flashcard Generator - Setup")
    print("=" * 60)
    print()

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 7):
        print("❌ Error: Python 3.7 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def install_dependencies():
    """Install Python dependencies"""
    print("📦 Installing Python dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        return False

def create_env_file():
    """Create .env file if it doesn't exist"""
    env_file = ".env"
    if os.path.exists(env_file):
        print("✅ .env file already exists")
        return True
    
    print("📝 Creating .env file...")
    env_content = """# Flask Configuration
SECRET_KEY=your-secret-key-change-this-in-production
FLASK_ENV=development
FLASK_DEBUG=True

# Database Configuration
DATABASE_URL=mysql://root:password@localhost/flashcard_generator

# Hugging Face API Configuration (Optional)
HUGGING_FACE_API_KEY=your-hugging-face-api-key-here
"""
    
    try:
        with open(env_file, 'w') as f:
            f.write(env_content)
        print("✅ .env file created")
        print("⚠️  Please update the .env file with your actual database credentials and API keys")
        return True
    except Exception as e:
        print(f"❌ Failed to create .env file: {e}")
        return False

def test_mysql_connection():
    """Test MySQL connection"""
    print("🔍 Testing MySQL connection...")
    
    # Get database URL from environment or use default
    database_url = os.environ.get('DATABASE_URL', 'mysql://root:password@localhost/flashcard_generator')
    
    # Parse database URL
    try:
        # Simple parsing for mysql://user:password@host/database
        parts = database_url.replace('mysql://', '').split('@')
        user_pass = parts[0].split(':')
        host_db = parts[1].split('/')
        
        user = user_pass[0]
        password = user_pass[1] if len(user_pass) > 1 else ''
        host = host_db[0]
        database = host_db[1] if len(host_db) > 1 else 'flashcard_generator'
        
        # Test connection
        connection = mysql.connector.connect(
            host=host,
            user=user,
            password=password,
            database=database
        )
        
        if connection.is_connected():
            print("✅ MySQL connection successful")
            connection.close()
            return True
            
    except Error as e:
        print(f"❌ MySQL connection failed: {e}")
        print("\n📋 To fix this:")
        print("1. Make sure MySQL server is running")
        print("2. Create the database: CREATE DATABASE flashcard_generator;")
        print("3. Update the DATABASE_URL in your .env file")
        return False

def create_database_tables():
    """Create database tables"""
    print("🗄️  Creating database tables...")
    try:
        from app import app, db
        with app.app_context():
            db.create_all()
        print("✅ Database tables created successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to create database tables: {e}")
        return False

def main():
    """Main setup function"""
    print_banner()
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Create .env file
    if not create_env_file():
        sys.exit(1)
    
    # Test MySQL connection
    if not test_mysql_connection():
        print("\n⚠️  MySQL connection failed. Please fix the connection and run setup again.")
        print("   You can still run the application with SQLite for testing.")
        response = input("Continue with setup? (y/n): ")
        if response.lower() != 'y':
            sys.exit(1)
    
    # Create database tables
    if not create_database_tables():
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("🎉 Setup completed successfully!")
    print("=" * 60)
    print("\n📋 Next steps:")
    print("1. Update your .env file with correct database credentials")
    print("2. (Optional) Add your Hugging Face API key for AI features")
    print("3. Run the application: python app.py")
    print("4. Open http://localhost:5000 in your browser")
    print("\n📚 For more information, see README_FLASK.md")
    print("\nHappy studying! 🎓")

if __name__ == "__main__":
    main()
