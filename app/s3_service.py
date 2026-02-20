"""
AWS S3 Service for file storage operations
"""
import boto3
from botocore.exceptions import ClientError
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class S3Service:
    """
    Handles all S3 storage operations for encrypted files
    """
    
    def __init__(self, aws_access_key_id: str, aws_secret_access_key: str, 
                 region: str, bucket_name: str):
        """
        Initialize S3 service
        
        Args:
            aws_access_key_id: AWS access key
            aws_secret_access_key: AWS secret key
            region: AWS region
            bucket_name: S3 bucket name
        """
        self.bucket_name = bucket_name
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=aws_access_key_id,
            aws_secret_access_key=aws_secret_access_key,
            region_name=region
        )
    
    def upload_file(self, file_data: bytes, object_key: str) -> bool:
        """
        Upload encrypted file to S3
        
        Args:
            file_data: Encrypted file bytes
            object_key: Unique key for the object in S3
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=object_key,
                Body=file_data,
                ServerSideEncryption='AES256'  # Additional S3 server-side encryption
            )
            logger.info(f"Uploaded file to S3: {object_key}")
            return True
        except ClientError as e:
            logger.error(f"Error uploading to S3: {e}")
            return False
    
    def download_file(self, object_key: str) -> Optional[bytes]:
        """
        Download file from S3
        
        Args:
            object_key: S3 object key
            
        Returns:
            File bytes if successful, None otherwise
        """
        try:
            response = self.s3_client.get_object(
                Bucket=self.bucket_name,
                Key=object_key
            )
            file_data = response['Body'].read()
            logger.info(f"Downloaded file from S3: {object_key}")
            return file_data
        except ClientError as e:
            logger.error(f"Error downloading from S3: {e}")
            return None
    
    def delete_file(self, object_key: str) -> bool:
        """
        Delete file from S3
        
        Args:
            object_key: S3 object key
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=object_key
            )
            logger.info(f"Deleted file from S3: {object_key}")
            return True
        except ClientError as e:
            logger.error(f"Error deleting from S3: {e}")
            return False
    
    def generate_presigned_url(self, object_key: str, expiration: int = 3600) -> Optional[str]:
        """
        Generate a presigned URL for temporary access
        
        Args:
            object_key: S3 object key
            expiration: URL expiration time in seconds (default 1 hour)
            
        Returns:
            Presigned URL if successful, None otherwise
        """
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': self.bucket_name,
                    'Key': object_key
                },
                ExpiresIn=expiration
            )
            return url
        except ClientError as e:
            logger.error(f"Error generating presigned URL: {e}")
            return None
    
    def check_bucket_exists(self) -> bool:
        """
        Check if the configured bucket exists
        
        Returns:
            True if bucket exists, False otherwise
        """
        try:
            self.s3_client.head_bucket(Bucket=self.bucket_name)
            return True
        except ClientError:
            return False
