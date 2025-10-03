import os

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@localhost:5432/hoteldb')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.getenv('SECRET_KEY', 'devsecret')
    JWT_ALGORITHM = os.getenv('JWT_ALGORITHM', 'HS256')
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')