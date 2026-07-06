import os


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "bats-dev-secret-change-me-for-production-2026")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "bats-jwt-dev-secret-change-me-for-production-2026")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///bats.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_AS_ASCII = False
    MAX_CONTENT_LENGTH = 8 * 1024 * 1024
    AUTO_CREATE_DB = os.getenv("AUTO_CREATE_DB", "true").lower() == "true"
    HOST = os.getenv("HOST", "127.0.0.1")
    PORT = int(os.getenv("PORT", "5050"))
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"

    # MySQL example:
    # DATABASE_URL=mysql+pymysql://root:password@127.0.0.1:3306/bats_db?charset=utf8mb4
