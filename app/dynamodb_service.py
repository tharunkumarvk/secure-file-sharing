"""
AWS DynamoDB Service for metadata storage
"""
import boto3
from botocore.exceptions import ClientError
from typing import Optional, Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class DynamoDBService:
    """
    Handles all DynamoDB operations for content metadata
    """
    
    def __init__(self, aws_access_key_id: str, aws_secret_access_key: str,
                 region: str, table_name: str):
        """
        Initialize DynamoDB service
        
        Args:
            aws_access_key_id: AWS access key
            aws_secret_access_key: AWS secret key
            region: AWS region
            table_name: DynamoDB table name
        """
        self.table_name = table_name
        self.dynamodb = boto3.resource(
            'dynamodb',
            aws_access_key_id=aws_access_key_id,
            aws_secret_access_key=aws_secret_access_key,
            region_name=region
        )
        self.table = self.dynamodb.Table(table_name)
    
    def create_content_record(self, record: Dict[str, Any]) -> bool:
        """
        Create a new content record in DynamoDB
        
        Args:
            record: Dictionary containing content metadata
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.table.put_item(Item=record)
            logger.info(f"Created record with access_code: {record.get('access_code')}")
            return True
        except ClientError as e:
            logger.error(f"Error creating DynamoDB record: {e}")
            return False
    
    def get_content_record(self, access_code: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve content record by access code
        
        Args:
            access_code: Unique access code
            
        Returns:
            Record dictionary if found, None otherwise
        """
        try:
            response = self.table.get_item(Key={'access_code': access_code})
            if 'Item' in response:
                logger.info(f"Retrieved record for access_code: {access_code}")
                return response['Item']
            return None
        except ClientError as e:
            logger.error(f"Error retrieving DynamoDB record: {e}")
            return None
    
    def update_download_count(self, access_code: str) -> bool:
        """
        Increment download count for a record
        
        Args:
            access_code: Unique access code
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.table.update_item(
                Key={'access_code': access_code},
                UpdateExpression='SET download_count = download_count + :inc',
                ExpressionAttributeValues={':inc': 1}
            )
            logger.info(f"Updated download count for access_code: {access_code}")
            return True
        except ClientError as e:
            logger.error(f"Error updating download count: {e}")
            return False
    
    def delete_content_record(self, access_code: str) -> bool:
        """
        Delete content record from DynamoDB
        
        Args:
            access_code: Unique access code
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.table.delete_item(Key={'access_code': access_code})
            logger.info(f"Deleted record with access_code: {access_code}")
            return True
        except ClientError as e:
            logger.error(f"Error deleting DynamoDB record: {e}")
            return False
    
    def check_table_exists(self) -> bool:
        """
        Check if the configured table exists
        
        Returns:
            True if table exists, False otherwise
        """
        try:
            self.table.load()
            return True
        except ClientError:
            return False
    
    def is_expired(self, record: Dict[str, Any]) -> bool:
        """
        Check if a record has expired
        
        Args:
            record: Content record dictionary
            
        Returns:
            True if expired, False otherwise
        """
        expires_at = record.get('expires_at')
        if not expires_at:
            return False
        
        try:
            expiry_datetime = datetime.fromisoformat(expires_at.replace('Z', '+00:00'))
            return datetime.utcnow() > expiry_datetime.replace(tzinfo=None)
        except Exception as e:
            logger.error(f"Error checking expiration: {e}")
            return False
    
    def has_downloads_remaining(self, record: Dict[str, Any]) -> bool:
        """
        Check if a record has downloads remaining
        
        Args:
            record: Content record dictionary
            
        Returns:
            True if downloads remaining, False otherwise
        """
        download_count = record.get('download_count', 0)
        max_downloads = record.get('max_downloads', 0)
        return download_count < max_downloads
