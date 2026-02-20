"""
FastAPI Main Application
Cloud-Based Secure File and Text Sharing System
"""
from fastapi import FastAPI, File, UploadFile, Form, HTTPException, status
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timedelta
from typing import Optional
import io
import logging

from app.config import get_settings
from app.encryption import EncryptionService
from app.s3_service import S3Service
from app.dynamodb_service import DynamoDBService
from app.models import (
    UploadResponse, 
    DownloadTextResponse, 
    ErrorResponse,
    ContentRecord
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Secure File Sharing System",
    description="Cloud-based secure file and text sharing with encryption",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load settings
settings = get_settings()

# Initialize services
encryption_service = EncryptionService(settings.master_encryption_key)
s3_service = S3Service(
    aws_access_key_id=settings.aws_access_key_id,
    aws_secret_access_key=settings.aws_secret_access_key,
    region=settings.aws_region,
    bucket_name=settings.s3_bucket_name
)
dynamodb_service = DynamoDBService(
    aws_access_key_id=settings.aws_access_key_id,
    aws_secret_access_key=settings.aws_secret_access_key,
    region=settings.aws_region,
    table_name=settings.dynamodb_table_name
)


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - API health check"""
    return {
        "status": "online",
        "service": "Secure File Sharing System",
        "version": "1.0.0"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check including AWS services"""
    health_status = {
        "api": "healthy",
        "s3": s3_service.check_bucket_exists(),
        "dynamodb": dynamodb_service.check_table_exists()
    }
    
    all_healthy = all(health_status.values())
    status_code = status.HTTP_200_OK if all_healthy else status.HTTP_503_SERVICE_UNAVAILABLE
    
    return JSONResponse(content=health_status, status_code=status_code)


@app.post("/upload", response_model=UploadResponse, tags=["Upload"])
async def upload_content(
    file: Optional[UploadFile] = File(None),
    text: Optional[str] = Form(None),
    max_downloads: int = Form(default=5),
    expiry_hours: int = Form(default=24)
):
    """
    Upload file or text content
    
    - **file**: File to upload (optional)
    - **text**: Text content to share (optional)
    - **max_downloads**: Maximum number of downloads allowed (1-100, default: 5)
    - **expiry_hours**: Expiration time in hours (1-168, default: 24)
    
    Returns access code and expiration time
    """
    
    # Validation: exactly one must be provided
    if not file and not text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either file or text must be provided"
        )
    
    if file and text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide either file or text, not both"
        )
    
    # Validate parameters
    if max_downloads < 1 or max_downloads > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="max_downloads must be between 1 and 100"
        )
    
    if expiry_hours < 1 or expiry_hours > 168:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="expiry_hours must be between 1 and 168 (7 days)"
        )
    
    # Generate unique access code
    access_code = encryption_service.generate_access_code(settings.access_code_length)
    
    # Calculate expiration time
    created_at = datetime.utcnow()
    expires_at = created_at + timedelta(hours=expiry_hours)
    
    try:
        if file:
            # Handle file upload
            file_data = await file.read()
            file_size = len(file_data)
            
            # Validate file size
            max_size_bytes = settings.max_file_size_mb * 1024 * 1024
            if file_size > max_size_bytes:
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail=f"File size exceeds {settings.max_file_size_mb}MB limit"
                )
            
            # Calculate SHA-256 hash for integrity
            sha256_hash = encryption_service.calculate_sha256(file_data)
            
            # Encrypt file
            encrypted_data, aes_key, iv = encryption_service.encrypt_file(file_data)
            
            # Generate S3 object key
            s3_object_key = f"{access_code}/{file.filename}"
            
            # Upload to S3
            if not s3_service.upload_file(encrypted_data, s3_object_key):
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to upload file to storage"
                )
            
            # Create metadata record
            record = ContentRecord(
                access_code=access_code,
                content_type="file",
                s3_object_key=s3_object_key,
                encrypted_aes_key=aes_key,
                iv=iv,
                file_name=file.filename,
                file_size=file_size,
                created_at=created_at.isoformat() + 'Z',
                expires_at=expires_at.isoformat() + 'Z',
                download_count=0,
                max_downloads=max_downloads,
                sha256_hash=sha256_hash
            )
            
            # Save to DynamoDB
            if not dynamodb_service.create_content_record(record.to_dynamodb_item()):
                # Cleanup S3 if DynamoDB fails
                s3_service.delete_file(s3_object_key)
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to save metadata"
                )
            
            return UploadResponse(
                access_code=access_code,
                expires_at=expires_at.isoformat() + 'Z',
                content_type="file",
                file_name=file.filename,
                file_size=file_size
            )
        
        else:
            # Handle text upload
            if not text or len(text.strip()) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Text content cannot be empty"
                )
            
            # Calculate SHA-256 hash
            sha256_hash = encryption_service.calculate_sha256(text.encode('utf-8'))
            
            # Encrypt text
            encrypted_text, aes_key, iv = encryption_service.encrypt_text(text)
            
            # Create metadata record
            record = ContentRecord(
                access_code=access_code,
                content_type="text",
                encrypted_text=encrypted_text,
                encrypted_aes_key=aes_key,
                iv=iv,
                created_at=created_at.isoformat() + 'Z',
                expires_at=expires_at.isoformat() + 'Z',
                download_count=0,
                max_downloads=max_downloads,
                sha256_hash=sha256_hash
            )
            
            # Save to DynamoDB
            if not dynamodb_service.create_content_record(record.to_dynamodb_item()):
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to save metadata"
                )
            
            return UploadResponse(
                access_code=access_code,
                expires_at=expires_at.isoformat() + 'Z',
                content_type="text"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error during upload"
        )


@app.get("/download/{access_code}", tags=["Download"])
async def download_content(access_code: str):
    """
    Download content using access code
    
    - **access_code**: Unique access code from upload
    
    Returns file download or JSON with text content
    """
    
    try:
        # Retrieve metadata from DynamoDB
        record = dynamodb_service.get_content_record(access_code)
        
        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Content not found or access code is invalid"
            )
        
        # Check if expired
        if dynamodb_service.is_expired(record):
            # Cleanup expired content
            if record.get('s3_object_key'):
                s3_service.delete_file(record['s3_object_key'])
            dynamodb_service.delete_content_record(access_code)
            
            raise HTTPException(
                status_code=status.HTTP_410_GONE,
                detail="Content has expired"
            )
        
        # Check download limit
        if not dynamodb_service.has_downloads_remaining(record):
            # Cleanup content that reached download limit
            if record.get('s3_object_key'):
                s3_service.delete_file(record['s3_object_key'])
            dynamodb_service.delete_content_record(access_code)
            
            raise HTTPException(
                status_code=status.HTTP_410_GONE,
                detail="Download limit reached"
            )
        
        # Increment download count
        dynamodb_service.update_download_count(access_code)
        
        content_type = record.get('content_type')
        aes_key = record.get('encrypted_aes_key')
        iv = record.get('iv')
        
        if content_type == 'file':
            # Download and decrypt file
            s3_object_key = record.get('s3_object_key')
            encrypted_data = s3_service.download_file(s3_object_key)
            
            if not encrypted_data:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to retrieve file"
                )
            
            # Decrypt file
            decrypted_data = encryption_service.decrypt_file(encrypted_data, aes_key, iv)
            
            # Return as streaming response
            file_name = record.get('file_name', 'download')
            return StreamingResponse(
                io.BytesIO(decrypted_data),
                media_type='application/octet-stream',
                headers={
                    'Content-Disposition': f'attachment; filename="{file_name}"',
                    'X-Remaining-Downloads': str(record['max_downloads'] - record['download_count'] - 1),
                    'X-Expires-At': record['expires_at']
                }
            )
        
        elif content_type == 'text':
            # Decrypt text
            encrypted_text = record.get('encrypted_text')
            decrypted_text = encryption_service.decrypt_text(encrypted_text, aes_key, iv)
            
            return DownloadTextResponse(
                content_type="text",
                text=decrypted_text,
                remaining_downloads=record['max_downloads'] - record['download_count'] - 1,
                expires_at=record['expires_at']
            )
        
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Invalid content type"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Download error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error during download"
        )


@app.delete("/delete/{access_code}", tags=["Management"])
async def delete_content(access_code: str):
    """
    Manually delete content before expiration
    
    - **access_code**: Unique access code
    """
    
    try:
        # Retrieve metadata
        record = dynamodb_service.get_content_record(access_code)
        
        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Content not found"
            )
        
        # Delete from S3 if it's a file
        if record.get('s3_object_key'):
            s3_service.delete_file(record['s3_object_key'])
        
        # Delete from DynamoDB
        dynamodb_service.delete_content_record(access_code)
        
        return {"message": "Content deleted successfully"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error during deletion"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
