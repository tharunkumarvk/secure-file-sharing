"""
Configuration management using Pydantic Settings
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # AWS Configuration
    aws_access_key_id: str
    aws_secret_access_key: str
    aws_region: str = "us-east-1"
    s3_bucket_name: str
    
    # DynamoDB Configuration
    dynamodb_table_name: str = "shared_content"
    
    # Application Configuration
    max_file_size_mb: int = 100
    default_expiry_hours: int = 24
    default_max_downloads: int = 5
    access_code_length: int = 12
    
    # Security
    master_encryption_key: str
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
