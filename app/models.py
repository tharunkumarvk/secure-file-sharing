"""
Pydantic models and schemas for request/response validation
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


class UploadResponse(BaseModel):
    """Response model for upload endpoint"""
    access_code: str = Field(..., description="Unique access code for downloading content")
    expires_at: str = Field(..., description="ISO format expiration timestamp")
    content_type: str = Field(..., description="Type of content: 'file' or 'text'")
    file_name: Optional[str] = Field(None, description="Original filename if file was uploaded")
    file_size: Optional[int] = Field(None, description="File size in bytes")


class DownloadTextResponse(BaseModel):
    """Response model for text download"""
    content_type: str = Field(default="text", description="Content type")
    text: str = Field(..., description="Decrypted text content")
    remaining_downloads: int = Field(..., description="Number of downloads remaining")
    expires_at: str = Field(..., description="ISO format expiration timestamp")


class ErrorResponse(BaseModel):
    """Error response model"""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Additional error details")


class ContentRecord(BaseModel):
    """Content metadata record for DynamoDB"""
    access_code: str
    content_type: str  # 'file' or 'text'
    s3_object_key: Optional[str] = None
    encrypted_text: Optional[str] = None
    encrypted_aes_key: str
    iv: str  # Initialization vector for decryption
    file_name: Optional[str] = None
    file_size: Optional[int] = None
    created_at: str
    expires_at: str
    download_count: int = 0
    max_downloads: int
    sha256_hash: Optional[str] = None  # For integrity verification
    
    def to_dynamodb_item(self) -> dict:
        """Convert to DynamoDB item format"""
        item = self.model_dump(exclude_none=True)
        return item
    
    @classmethod
    def from_dynamodb_item(cls, item: dict) -> "ContentRecord":
        """Create from DynamoDB item"""
        return cls(**item)


class UploadRequest(BaseModel):
    """Validation model for upload parameters"""
    max_downloads: int = Field(default=5, ge=1, le=100, description="Maximum number of downloads allowed")
    expiry_hours: int = Field(default=24, ge=1, le=168, description="Expiration time in hours (max 7 days)")
    
    @field_validator('max_downloads')
    @classmethod
    def validate_max_downloads(cls, v):
        if v < 1 or v > 100:
            raise ValueError('max_downloads must be between 1 and 100')
        return v
    
    @field_validator('expiry_hours')
    @classmethod
    def validate_expiry_hours(cls, v):
        if v < 1 or v > 168:
            raise ValueError('expiry_hours must be between 1 and 168 (7 days)')
        return v
