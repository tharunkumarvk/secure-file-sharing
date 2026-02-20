# Quick Start Guide

## Local Development Setup

### 1. Install Python Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Generate Master Encryption Key

```bash
python generate_key.py
```

Copy the generated key - you'll need it for the `.env` file.

### 3. Configure Environment Variables

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Edit `.env` and fill in:

```env
# AWS credentials (from AWS IAM user)
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
AWS_REGION=us-east-1

# S3 bucket name (create this in AWS S3 console)
S3_BUCKET_NAME=your-unique-bucket-name

# DynamoDB table name
DYNAMODB_TABLE_NAME=shared_content

# Paste the generated encryption key here
MASTER_ENCRYPTION_KEY=your_generated_key_here
```

### 4. Set Up AWS Resources

```bash
python setup_aws.py
```

This will:
- Verify your S3 bucket exists
- Create the DynamoDB table
- Confirm everything is ready

### 5. Run the Application

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### 6. Test the API

```bash
# View API documentation
Open browser: http://localhost:8000/docs

# Or run automated tests
python test_api.py
```

## API Usage Examples

### Upload Text

```bash
curl -X POST "http://localhost:8000/upload" \
  -F "text=This is my secret message" \
  -F "max_downloads=5" \
  -F "expiry_hours=24"
```

Response:
```json
{
  "access_code": "abc123xyz789",
  "expires_at": "2024-01-02T12:00:00Z",
  "content_type": "text"
}
```

### Upload File

```bash
curl -X POST "http://localhost:8000/upload" \
  -F "file=@myfile.pdf" \
  -F "max_downloads=3" \
  -F "expiry_hours=48"
```

### Download Content

```bash
curl "http://localhost:8000/download/abc123xyz789"
```

For files, this will download the file. For text, it returns JSON:

```json
{
  "content_type": "text",
  "text": "This is my secret message",
  "remaining_downloads": 4,
  "expires_at": "2024-01-02T12:00:00Z"
}
```

### Delete Content

```bash
curl -X DELETE "http://localhost:8000/delete/abc123xyz789"
```

## Interactive API Documentation

FastAPI provides automatic interactive documentation:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

You can test all endpoints directly from the browser!

## Troubleshooting

### "AccessDenied" errors
- Check your AWS credentials in `.env`
- Verify IAM user has S3 and DynamoDB permissions

### "Bucket does not exist"
- Create the S3 bucket in AWS console
- Update `S3_BUCKET_NAME` in `.env`

### "Table not found"
- Run `python setup_aws.py` to create the DynamoDB table

### Import errors
- Make sure virtual environment is activated
- Run `pip install -r requirements.txt`

## Next Steps

- Deploy to Render or Railway (see DEPLOYMENT.md)
- Customize expiration and download limits
- Add custom domain
- Set up monitoring
