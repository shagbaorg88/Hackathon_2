import os
from dotenv import load_dotenv

# Load environment variables from .env file (optional)
try:
    load_dotenv()
except:
    pass  # Continue without .env file

class Config:
    """Base configuration class"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///flashcard_generator.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Hugging Face API Configuration
    HUGGING_FACE_API_KEY = os.environ.get('HUGGING_FACE_API_KEY')
    HUGGING_FACE_API_URL = "https://api-inference.huggingface.co/models/deepset/roberta-base-squad2"
    
    # Flask Configuration
    DEBUG = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
