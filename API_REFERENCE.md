# API Reference

Complete API documentation for the Secure File Sharing System.

**Base URL**: `https://your-domain.com` (or `http://localhost:8000` for local development)

---

## Endpoints Overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Root endpoint |
| GET | `/health` | Health check |
| POST | `/upload` | Upload file or text |
| GET | `/download/{access_code}` | Download content |
| DELETE | `/delete/{access_code}` | Delete content |

---

## Authentication

Currently, no authentication is required. Access is controlled solely by access codes.

> **Note**: For production, consider adding API keys or rate limiting.

---

## Endpoints

### 1. Root Endpoint

```http
GET /
```

Returns basic API information.

**Response**: `200 OK`
```json
{
  "status": "online",
  "service": "Secure File Sharing System",
  "version": "1.0.0"
}
```

---

### 2. Health Check

```http
GET /health
```

Checks API and AWS services health.

**Response**: `200 OK` (all healthy) or `503 Service Unavailable` (issues detected)

```json
{
  "api": "healthy",
  "s3": true,
  "dynamodb": true
}
```

**Status Indicators**:
- `api`: Always "healthy" if API is responding
- `s3`: `true` if S3 bucket is accessible
- `dynamodb`: `true` if DynamoDB table exists

---

### 3. Upload Content

```http
POST /upload
```

Upload a file or text content with encryption.

**Content-Type**: `multipart/form-data`

**Parameters**:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `file` | File | No* | - | File to upload |
| `text` | String | No* | - | Text content to share |
| `max_downloads` | Integer | No | 5 | Maximum downloads allowed (1-100) |
| `expiry_hours` | Integer | No | 24 | Expiration time in hours (1-168) |

*Either `file` OR `text` must be provided, but not both.

**Validation Rules**:
- File size limit: 100 MB (configurable)
- `max_downloads`: Must be between 1 and 100
- `expiry_hours`: Must be between 1 and 168 (7 days)
- Text cannot be empty

**Example Request (Text)**:

```bash
curl -X POST "https://your-domain.com/upload" \
  -F "text=This is my secret message" \
  -F "max_downloads=5" \
  -F "expiry_hours=24"
```

**Example Request (File)**:

```bash
curl -X POST "https://your-domain.com/upload" \
  -F "file=@document.pdf" \
  -F "max_downloads=3" \
  -F "expiry_hours=48"
```

**Success Response**: `200 OK`

```json
{
  "access_code": "abc123xyz789",
  "expires_at": "2024-01-02T12:00:00Z",
  "content_type": "file",
  "file_name": "document.pdf",
  "file_size": 524288
}
```

For text uploads, `file_name` and `file_size` will be `null`.

**Error Responses**:

`400 Bad Request` - Validation error
```json
{
  "detail": "Either file or text must be provided"
}
```

`413 Payload Too Large` - File exceeds size limit
```json
{
  "detail": "File size exceeds 100MB limit"
}
```

`500 Internal Server Error` - Server error
```json
{
  "detail": "Failed to upload file to storage"
}
```

---

### 4. Download Content

```http
GET /download/{access_code}
```

Download and decrypt content using access code.

**Path Parameters**:

| Parameter | Type | Description |
|-----------|------|-------------|
| `access_code` | String | Unique access code from upload |

**Example Request**:

```bash
curl "https://your-domain.com/download/abc123xyz789"
```

**Success Response (Text)**: `200 OK`

```json
{
  "content_type": "text",
  "text": "This is my secret message",
  "remaining_downloads": 4,
  "expires_at": "2024-01-02T12:00:00Z"
}
```

**Success Response (File)**: `200 OK`

Returns the file as binary data with headers:

```http
Content-Type: application/octet-stream
Content-Disposition: attachment; filename="document.pdf"
X-Remaining-Downloads: 2
X-Expires-At: 2024-01-02T12:00:00Z
```

**Error Responses**:

`404 Not Found` - Invalid access code
```json
{
  "detail": "Content not found or access code is invalid"
}
```

`410 Gone` - Content expired or download limit reached
```json
{
  "detail": "Content has expired"
}
```
or
```json
{
  "detail": "Download limit reached"
}
```

`500 Internal Server Error` - Server error
```json
{
  "detail": "Failed to retrieve file"
}
```

**Important Notes**:
- Each successful download increments the download counter
- Content is automatically deleted when:
  - Download limit is reached
  - Expiration time passes
- Decryption happens server-side transparently

---

### 5. Delete Content

```http
DELETE /delete/{access_code}
```

Manually delete content before expiration.

**Path Parameters**:

| Parameter | Type | Description |
|-----------|------|-------------|
| `access_code` | String | Access code of content to delete |

**Example Request**:

```bash
curl -X DELETE "https://your-domain.com/download/abc123xyz789"
```

**Success Response**: `200 OK`

```json
{
  "message": "Content deleted successfully"
}
```

**Error Responses**:

`404 Not Found` - Content not found
```json
{
  "detail": "Content not found"
}
```

`500 Internal Server Error` - Server error
```json
{
  "detail": "Internal server error during deletion"
}
```

**Note**: This permanently deletes the content from both S3 and DynamoDB.

---

## Response Codes

| Code | Status | Description |
|------|--------|-------------|
| 200 | OK | Request successful |
| 400 | Bad Request | Invalid parameters |
| 404 | Not Found | Resource not found |
| 410 | Gone | Resource expired or exhausted |
| 413 | Payload Too Large | File size exceeds limit |
| 500 | Internal Server Error | Server error |
| 503 | Service Unavailable | AWS services unavailable |

---

## Rate Limiting

Currently not implemented. Recommended for production:

- Upload: 10 requests per minute per IP
- Download: 30 requests per minute per IP
- Delete: 5 requests per minute per IP

---

## Interactive Documentation

FastAPI provides interactive API documentation:

- **Swagger UI**: `https://your-domain.com/docs`
- **ReDoc**: `https://your-domain.com/redoc`

These interfaces allow you to:
- View all endpoints
- See request/response schemas
- Test API calls directly from browser
- Download OpenAPI specification

---

## Code Examples

### Python

```python
import requests

# Upload text
response = requests.post(
    'https://your-domain.com/upload',
    data={
        'text': 'Secret message',
        'max_downloads': 5,
        'expiry_hours': 24
    }
)
result = response.json()
access_code = result['access_code']

# Download text
response = requests.get(f'https://your-domain.com/download/{access_code}')
data = response.json()
print(data['text'])
```

### JavaScript

```javascript
// Upload file
const formData = new FormData();
formData.append('file', fileInput.files[0]);
formData.append('max_downloads', '5');
formData.append('expiry_hours', '24');

const uploadResponse = await fetch('https://your-domain.com/upload', {
    method: 'POST',
    body: formData
});
const uploadData = await uploadResponse.json();
const accessCode = uploadData.access_code;

// Download file
const downloadResponse = await fetch(`https://your-domain.com/download/${accessCode}`);
const blob = await downloadResponse.blob();
// Trigger download
const url = window.URL.createObjectURL(blob);
const a = document.createElement('a');
a.href = url;
a.download = 'filename.pdf';
a.click();
```

### cURL

```bash
# Upload file
curl -X POST "https://your-domain.com/upload" \
  -F "file=@myfile.pdf" \
  -F "max_downloads=3" \
  -F "expiry_hours=48"

# Download file
curl -O -J "https://your-domain.com/download/ACCESS_CODE"

# Upload text
curl -X POST "https://your-domain.com/upload" \
  -F "text=Hello World" \
  -F "max_downloads=1" \
  -F "expiry_hours=1"

# Download text
curl "https://your-domain.com/download/ACCESS_CODE"

# Delete content
curl -X DELETE "https://your-domain.com/delete/ACCESS_CODE"
```

---

## Data Models

### UploadResponse

```typescript
{
  access_code: string;      // Unique access code
  expires_at: string;       // ISO 8601 timestamp
  content_type: "file" | "text";
  file_name?: string;       // Only for files
  file_size?: number;       // Only for files (bytes)
}
```

### DownloadTextResponse

```typescript
{
  content_type: "text";
  text: string;             // Decrypted text content
  remaining_downloads: number;
  expires_at: string;       // ISO 8601 timestamp
}
```

### ErrorResponse

```typescript
{
  detail: string;           // Error message
}
```

---

## Security Considerations

1. **HTTPS Only**: Always use HTTPS in production
2. **Access Codes**: Store securely, treat like passwords
3. **File Types**: Server accepts any file type - validate on client
4. **Size Limits**: Respect the 100MB limit
5. **Rate Limiting**: Implement client-side throttling
6. **Sensitive Data**: Content is encrypted, but avoid PII when possible

---

## Versioning

Current version: `1.0.0`

API versioning not yet implemented. Breaking changes will be announced.

---

## Support

- **Documentation**: `/docs` endpoint
- **Issues**: GitHub repository
- **Email**: support@your-domain.com
