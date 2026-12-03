"""Cấu hình dùng chung. Giá trị thật nằm trong file .env (không push lên GitHub)."""
import os
from dotenv import load_dotenv
 
load_dotenv()
 
 
class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")
 
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = os.getenv("DB_PORT", "5432")
    DB_NAME = os.getenv("DB_NAME", "bookshop")
    DB_USER = os.getenv("DB_USER", "postgres")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")