# Cloud-Based Secure File and Text Sharing System

A secure, cloud-based content sharing system built with FastAPI and AWS Always Free services.

## Features

- 🔒 Secure file and text sharing with AES-256 encryption
- 🔑 Auto-generated access codes
- ⏰ Configurable expiration times
- 📊 Download limit controls
- ☁️ AWS S3 for file storage
- 📝 DynamoDB for metadata
- 🚀 Ready for deployment on Render/Railway

## Architecture

- **Backend**: FastAPI
- **Storage**: Amazon S3 (Always Free)
- **Database**: Amazon DynamoDB (Always Free)
- **Encryption**: AES-256 + SHA-256

## Setup

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd secure_upload
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   - Copy `.env.example` to `.env`
   - Fill in your AWS credentials and configuration

5. **Run the application**
   ```bash
   uvicorn app.main:app --reload
   ```

## AWS Setup Required

### 1. Create S3 Bucket
- Go to AWS S3 Console
- Create a new bucket (note the name)
- Keep default settings (block public access)

### 2. Create DynamoDB Table
- Go to DynamoDB Console
- Create table with name: `shared_content`
- Partition key: `access_code` (String)
- Use on-demand billing

### 3. Create IAM User
- Go to IAM Console
- Create new user with programmatic access
- Attach policies:
  - `AmazonS3FullAccess`
  - `AmazonDynamoDBFullAccess`
- Save Access Key ID and Secret Access Key

## API Endpoints

### Upload Content
```http
POST /upload
Content-Type: multipart/form-data

Parameters:
- file: File (optional)
- text: string (optional)
- max_downloads: int (optional, default: 5)
- expiry_hours: int (optional, default: 24)

Response:
{
  "access_code": "abc123def456",
  "expires_at": "2024-01-02T12:00:00Z"
}
```

### Download Content
```http
GET /download/{access_code}

Response:
- File download (if file was uploaded)
- JSON with text content (if text was uploaded)
```

## Deployment

### Render
1. Create new Web Service
2. Connect your repository
3. Set build command: `pip install -r requirements.txt`
4. Set start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables from `.env`

### Railway
1. Create new project
2. Connect your repository
3. Add environment variables
4. Railway will auto-detect and deploy

## Security Features

- ✅ AES-256 encryption for all content
- ✅ Encrypted storage in S3 and DynamoDB
- ✅ Secure random access code generation
- ✅ SHA-256 integrity verification
- ✅ No raw S3 URLs exposed
- ✅ File size validation
- ✅ Download limit enforcement
- ✅ Automatic expiration

## License

MIT
