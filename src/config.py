import os

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'gmail_marketing_secret_key_2025_classic')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', f'sqlite:///{os.path.join(BASE_DIR, "gmail_marketing.db")}')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
