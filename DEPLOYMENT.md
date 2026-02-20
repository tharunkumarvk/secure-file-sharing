# Deployment Guide

## Prerequisites

Before deploying, you need:

1. ✅ AWS account with:
   - S3 bucket created
   - DynamoDB table created (run `setup_aws.py`)
   - IAM user with access keys

2. ✅ Git repository with your code

3. ✅ Master encryption key generated

---

## Option 1: Deploy to Render

### Step 1: Create Render Account
- Go to [render.com](https://render.com)
- Sign up for free account
- Connect your GitHub/GitLab account

### Step 2: Create New Web Service
1. Click "New +" → "Web Service"
2. Connect your repository
3. Configure:
   - **Name**: `secure-file-sharing`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Plan**: Free

### Step 3: Add Environment Variables

Go to "Environment" tab and add:

```
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
AWS_REGION=us-east-1
S3_BUCKET_NAME=your-bucket-name
DYNAMODB_TABLE_NAME=shared_content
MASTER_ENCRYPTION_KEY=your_generated_key
MAX_FILE_SIZE_MB=100
DEFAULT_EXPIRY_HOURS=24
DEFAULT_MAX_DOWNLOADS=5
ACCESS_CODE_LENGTH=12
```

### Step 4: Deploy
- Click "Create Web Service"
- Wait for deployment (2-5 minutes)
- Your API will be live at `https://your-service.onrender.com`

### Step 5: Test
```bash
curl https://your-service.onrender.com/health
```

---

## Option 2: Deploy to Railway

### Step 1: Create Railway Account
- Go to [railway.app](https://railway.app)
- Sign up with GitHub
- Create new project

### Step 2: Deploy from GitHub
1. Click "New Project"
2. Select "Deploy from GitHub repo"
3. Choose your repository
4. Railway auto-detects Python

### Step 3: Add Environment Variables

Go to "Variables" tab and add all the same environment variables as Render.

### Step 4: Configure
Railway will automatically:
- Install dependencies from `requirements.txt`
- Use the start command from `Procfile`
- Assign a public URL

### Step 5: Deploy
- Railway deploys automatically
- Get your URL from the dashboard
- Test the `/health` endpoint

---

## Option 3: Docker Deployment

### Build Docker Image

```bash
docker build -t secure-file-sharing .
```

### Run Locally with Docker

```bash
docker run -p 8000:8000 \
  -e AWS_ACCESS_KEY_ID=your_key \
  -e AWS_SECRET_ACCESS_KEY=your_secret \
  -e AWS_REGION=us-east-1 \
  -e S3_BUCKET_NAME=your-bucket \
  -e DYNAMODB_TABLE_NAME=shared_content \
  -e MASTER_ENCRYPTION_KEY=your_encryption_key \
  secure-file-sharing
```

### Deploy to Any Platform

The Docker image can be deployed to:
- AWS ECS/Fargate (free tier available)
- Google Cloud Run (free tier)
- Azure Container Instances
- Any Docker hosting platform

---

## Post-Deployment Checklist

### 1. Verify Health
```bash
curl https://your-domain.com/health
```

Expected response:
```json
{
  "api": "healthy",
  "s3": true,
  "dynamodb": true
}
```

### 2. Test Upload
```bash
curl -X POST https://your-domain.com/upload \
  -F "text=Test message"
```

### 3. Test Download
```bash
curl https://your-domain.com/download/ACCESS_CODE
```

### 4. Monitor Logs
- **Render**: Dashboard → Logs tab
- **Railway**: Deployments → View Logs
- **Docker**: `docker logs container-id`

---

## Security Best Practices

### Environment Variables
- ✅ Never commit `.env` file
- ✅ Use platform secret management
- ✅ Rotate AWS keys regularly

### CORS Configuration
Update `app/main.py` for production:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-frontend.com"],  # Specific domain
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"],
)
```

### Rate Limiting
Consider adding rate limiting for production:

```bash
pip install slowapi
```

### HTTPS
- Render/Railway provide HTTPS automatically
- For custom domains, use platform SSL certificates

---

## Monitoring and Maintenance

### AWS Free Tier Limits
- **S3**: 5GB storage, 20,000 GET requests/month
- **DynamoDB**: 25GB storage, 25 read/write capacity units

### Cleanup Expired Content
Create a scheduled job to delete expired content:

```python
# cleanup_job.py
from app.dynamodb_service import DynamoDBService
from datetime import datetime

# Scan for expired records and delete them
```

Schedule this with:
- Render: Cron Jobs (paid feature)
- Railway: Scheduled Tasks
- AWS Lambda: Free tier available

---

## Troubleshooting

### Deployment Fails
- Check build logs for errors
- Verify `requirements.txt` is correct
- Ensure Python version matches (3.11)

### 503 Service Unavailable
- Check environment variables are set
- Verify AWS credentials are valid
- Check S3 bucket and DynamoDB table exist

### Slow Performance
- Use AWS region closest to deployment
- Optimize file size limits
- Consider upgrading hosting plan

---

## Support

- API Documentation: `https://your-domain.com/docs`
- GitHub Issues: Post issues to your repository
- AWS Support: Check AWS console for service health

---

## Cost Optimization

### Always Free Services Used:
- ✅ S3: First 5GB free
- ✅ DynamoDB: 25GB free
- ✅ Render/Railway: Free tier web service

### Keep Costs Zero:
1. Monitor AWS Free Tier usage dashboard
2. Set up billing alerts in AWS
3. Implement automatic cleanup of old files
4. Use on-demand billing for DynamoDB

---

## Scaling Considerations

When you outgrow free tier:

1. **S3**: Pay only for storage used (~$0.023/GB)
2. **DynamoDB**: On-demand pricing based on requests
3. **Hosting**: Upgrade Render/Railway plan (~$7-20/month)

The architecture supports scaling to millions of requests with minimal code changes.
