# Security Documentation

## Overview

This document explains the security architecture and cryptographic implementation of the Secure File Sharing System.

---

## Encryption Architecture

### 1. AES-256 Symmetric Encryption

**Algorithm**: Advanced Encryption Standard (AES) with 256-bit keys  
**Mode**: CBC (Cipher Block Chaining)  
**Padding**: PKCS7

#### Why AES-256?
- Industry standard for data encryption
- NIST approved
- Computationally secure against brute-force attacks
- Fast encryption/decryption performance

#### Implementation Details

```python
# Key Generation
- Each file/text gets a unique AES-256 key (32 bytes)
- Keys generated using secrets.token_bytes(32)
- Cryptographically secure random number generator

# Initialization Vector (IV)
- Unique 16-byte IV per encryption operation
- Prevents identical plaintexts from producing identical ciphertexts
- Stored alongside encrypted data

# Encryption Process
1. Generate random AES key (256-bit)
2. Generate random IV (128-bit)
3. Pad data to AES block size (PKCS7)
4. Encrypt using AES-256-CBC
5. Store encrypted data + key + IV separately
```

### 2. SHA-256 Hashing

**Algorithm**: Secure Hash Algorithm 256-bit

#### Use Cases
- Content integrity verification
- Detecting tampering or corruption
- Optional access code derivation

#### Implementation
```python
sha256_hash = hashlib.sha256(original_data).hexdigest()
# Stored in DynamoDB for integrity checks
```

### 3. Secure Access Code Generation

**Method**: `secrets.token_urlsafe()`

#### Properties
- URL-safe base64 encoding
- Cryptographically secure random generation
- Default length: 12 characters
- Collision probability: Negligible (≈10^-18 for 1M codes)

#### Strength
```
12 characters from [A-Za-z0-9_-] = 64^12 combinations
≈ 4.7 x 10^21 possible codes
```

---

## Data Flow Security

### Upload Flow

```
1. Client sends file/text
   ↓
2. Server generates unique AES key
   ↓
3. Content encrypted with AES-256-CBC
   ↓
4. Encrypted content → S3 (with server-side encryption)
   ↓
5. AES key + IV + metadata → DynamoDB
   ↓
6. Access code returned to client
```

### Download Flow

```
1. Client provides access code
   ↓
2. Validate code & check expiration/limits
   ↓
3. Retrieve AES key + IV from DynamoDB
   ↓
4. Download encrypted content from S3
   ↓
5. Decrypt using AES key + IV
   ↓
6. Return decrypted content
```

---

## Security Layers

### Layer 1: Transport Security
- **HTTPS enforced** (TLS 1.2+)
- End-to-end encryption in transit
- Certificate validation

### Layer 2: Application Encryption
- **AES-256 encryption** before storage
- Unique keys per content item
- No plaintext stored

### Layer 3: AWS Server-Side Encryption
- **S3 SSE-AES256**: Additional encryption at rest
- **DynamoDB encryption**: Automatic encryption at rest
- AWS-managed encryption keys

### Layer 4: Access Control
- **Time-based expiration**: Automatic content deletion
- **Download limits**: Prevent unlimited access
- **Access code validation**: Required for all downloads

### Layer 5: Key Management
- **Master encryption key**: Environment variable (never hardcoded)
- **Per-content keys**: Generated independently
- **IV uniqueness**: Prevents pattern analysis

---

## Threat Model & Mitigations

### Threat 1: Unauthorized Access
**Risk**: Attacker tries to access content without code

**Mitigations**:
- ✅ Long, random access codes (4.7 x 10^21 combinations)
- ✅ No enumeration endpoint
- ✅ Rate limiting recommendations
- ✅ Download limits
- ✅ Automatic expiration

### Threat 2: Man-in-the-Middle Attacks
**Risk**: Attacker intercepts traffic

**Mitigation**:
- ✅ HTTPS required
- ✅ Content encrypted before transmission
- ✅ Key never transmitted with content

### Threat 3: Data Breach (S3/DynamoDB)
**Risk**: Attacker gains access to AWS storage

**Mitigations**:
- ✅ All content encrypted with unique keys
- ✅ Keys stored separately from content
- ✅ No master key in database
- ✅ AWS server-side encryption

### Threat 4: Brute Force Access Code
**Risk**: Automated attempts to guess codes

**Mitigations**:
- ✅ High entropy codes (64^12)
- ✅ Time-based expiration
- ✅ Download limits
- ⚠️ Recommendation: Add rate limiting

### Threat 5: Replay Attacks
**Risk**: Reusing intercepted requests

**Mitigations**:
- ✅ Download count tracking
- ✅ Expiration enforcement
- ✅ Unique access codes per upload

---

## Compliance & Best Practices

### OWASP Top 10 Coverage

1. **Broken Access Control**: ✅ Access code validation
2. **Cryptographic Failures**: ✅ AES-256 + proper key management
3. **Injection**: ✅ Pydantic validation, parameterized queries
4. **Insecure Design**: ✅ Secure by default, minimal attack surface
5. **Security Misconfiguration**: ✅ Environment-based config
6. **Vulnerable Components**: ✅ Regular dependency updates
7. **Authentication Failures**: ✅ Strong access codes
8. **Data Integrity Failures**: ✅ SHA-256 integrity checks
9. **Logging Failures**: ✅ Comprehensive logging
10. **SSRF**: ✅ No user-controlled URLs

### CIA Triad

- **Confidentiality**: ✅ AES-256 encryption
- **Integrity**: ✅ SHA-256 hashing
- **Availability**: ✅ AWS free tier redundancy

---

## Recommended Security Enhancements

### For Production Deployment

1. **Rate Limiting**
   ```python
   from slowapi import Limiter
   limiter = Limiter(key_func=get_remote_address)
   
   @app.post("/upload")
   @limiter.limit("10/minute")
   async def upload_content(...):
   ```

2. **Access Logging**
   ```python
   # Log all download attempts
   logger.info(f"Download attempt: {access_code} from {client_ip}")
   ```

3. **CAPTCHA Integration**
   - Prevent automated abuse
   - Add to upload/download endpoints

4. **Key Rotation**
   ```python
   # Implement periodic master key rotation
   # Re-encrypt content with new keys
   ```

5. **Monitoring & Alerts**
   - AWS CloudWatch for API errors
   - Alert on unusual patterns
   - Monitor failed access attempts

6. **Content Scanning**
   ```python
   # Integrate antivirus scanning for uploaded files
   # Block malicious content
   ```

---

## Security Maintenance

### Regular Tasks

- [ ] Update dependencies monthly
  ```bash
  pip list --outdated
  pip install -U package_name
  ```

- [ ] Rotate AWS access keys quarterly

- [ ] Review access logs weekly

- [ ] Monitor AWS Free Tier usage

- [ ] Test backup/recovery procedures

### Security Auditing

```bash
# Check for known vulnerabilities
pip install safety
safety check

# Code security analysis
pip install bandit
bandit -r app/
```

---

## Incident Response

### If Credentials Are Compromised

1. **Immediate Actions**:
   - Rotate AWS access keys
   - Generate new master encryption key
   - Review CloudTrail logs

2. **Impact Assessment**:
   - Check for unauthorized API access
   - Review S3 bucket access logs
   - Verify DynamoDB operations

3. **Recovery**:
   - Deploy with new credentials
   - Notify affected users if applicable
   - Document incident

---

## References

- [NIST AES Specification](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.197.pdf)
- [OWASP Cryptographic Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html)
- [AWS Security Best Practices](https://docs.aws.amazon.com/security/)
- [Python Cryptography Documentation](https://cryptography.io/)

---

## Questions & Support

For security questions or to report vulnerabilities:
- Create a private security advisory on GitHub
- Email: security@your-domain.com (configure this)
- Do not disclose vulnerabilities publicly
