#!/usr/bin/env python3
"""
Setup script to create AWS DynamoDB table
"""
import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

def create_dynamodb_table():
    """Create the shared_content DynamoDB table"""
    
    # Initialize DynamoDB client
    dynamodb = boto3.client(
        'dynamodb',
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
        region_name=os.getenv('AWS_REGION', 'us-east-1')
    )
    
    table_name = os.getenv('DYNAMODB_TABLE_NAME', 'shared_content')
    
    try:
        # Check if table already exists
        existing_tables = dynamodb.list_tables()['TableNames']
        if table_name in existing_tables:
            print(f"✓ Table '{table_name}' already exists")
            return True
        
        # Create table
        print(f"Creating table '{table_name}'...")
        
        response = dynamodb.create_table(
            TableName=table_name,
            KeySchema=[
                {
                    'AttributeName': 'access_code',
                    'KeyType': 'HASH'  # Partition key
                }
            ],
            AttributeDefinitions=[
                {
                    'AttributeName': 'access_code',
                    'AttributeType': 'S'  # String
                }
            ],
            BillingMode='PAY_PER_REQUEST',  # On-demand billing (Always Free eligible)
            Tags=[
                {
                    'Key': 'Application',
                    'Value': 'SecureFileSharing'
                }
            ]
        )
        
        # Wait for table to be created
        print("Waiting for table to be created...")
        waiter = dynamodb.get_waiter('table_exists')
        waiter.wait(TableName=table_name)
        
        print(f"✓ Table '{table_name}' created successfully!")
        return True
        
    except ClientError as e:
        print(f"✗ Error creating table: {e}")
        return False
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        return False


def verify_s3_bucket():
    """Verify S3 bucket exists"""
    
    s3 = boto3.client(
        's3',
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
        region_name=os.getenv('AWS_REGION', 'us-east-1')
    )
    
    bucket_name = os.getenv('S3_BUCKET_NAME')
    
    if not bucket_name:
        print("✗ S3_BUCKET_NAME not set in .env file")
        return False
    
    try:
        s3.head_bucket(Bucket=bucket_name)
        print(f"✓ S3 bucket '{bucket_name}' is accessible")
        return True
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == '404':
            print(f"✗ S3 bucket '{bucket_name}' does not exist")
        elif error_code == '403':
            print(f"✗ Access denied to S3 bucket '{bucket_name}'")
        else:
            print(f"✗ Error accessing S3 bucket: {e}")
        return False


if __name__ == "__main__":
    print("=" * 50)
    print("AWS Setup for Secure File Sharing System")
    print("=" * 50)
    print()
    
    # Verify S3 bucket
    print("1. Verifying S3 bucket...")
    s3_ok = verify_s3_bucket()
    print()
    
    # Create DynamoDB table
    print("2. Setting up DynamoDB table...")
    db_ok = create_dynamodb_table()
    print()
    
    print("=" * 50)
    if s3_ok and db_ok:
        print("✓ AWS setup completed successfully!")
        print("You can now run the application:")
        print("  uvicorn app.main:app --reload")
    else:
        print("✗ Setup completed with errors")
        print("Please fix the errors and run again")
    print("=" * 50)
