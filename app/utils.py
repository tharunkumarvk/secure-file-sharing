"""
Utility functions for the application
"""
from datetime import datetime
from typing import Optional


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Formatted string (e.g., "1.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def get_content_type_from_filename(filename: str) -> str:
    """
    Determine content type from filename
    
    Args:
        filename: Name of the file
        
    Returns:
        MIME type string
    """
    extension = filename.lower().split('.')[-1] if '.' in filename else ''
    
    content_types = {
        'txt': 'text/plain',
        'pdf': 'application/pdf',
        'png': 'image/png',
        'jpg': 'image/jpeg',
        'jpeg': 'image/jpeg',
        'gif': 'image/gif',
        'zip': 'application/zip',
        'json': 'application/json',
        'xml': 'application/xml',
        'mp4': 'video/mp4',
        'mp3': 'audio/mpeg',
    }
    
    return content_types.get(extension, 'application/octet-stream')


def is_valid_access_code_format(access_code: str) -> bool:
    """
    Validate access code format
    
    Args:
        access_code: Access code to validate
        
    Returns:
        True if valid, False otherwise
    """
    if not access_code:
        return False
    
    # Check length and characters (URL-safe base64)
    if len(access_code) < 8 or len(access_code) > 32:
        return False
    
    # Allow alphanumeric, hyphens, and underscores
    allowed_chars = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_')
    return all(c in allowed_chars for c in access_code)


def time_until_expiry(expires_at: str) -> Optional[str]:
    """
    Calculate time remaining until expiration
    
    Args:
        expires_at: ISO format timestamp
        
    Returns:
        Human-readable time string or None
    """
    try:
        expiry_datetime = datetime.fromisoformat(expires_at.replace('Z', '+00:00'))
        time_diff = expiry_datetime.replace(tzinfo=None) - datetime.utcnow()
        
        if time_diff.total_seconds() <= 0:
            return "Expired"
        
        hours = int(time_diff.total_seconds() // 3600)
        minutes = int((time_diff.total_seconds() % 3600) // 60)
        
        if hours > 24:
            days = hours // 24
            return f"{days} day{'s' if days != 1 else ''}"
        elif hours > 0:
            return f"{hours} hour{'s' if hours != 1 else ''}"
        else:
            return f"{minutes} minute{'s' if minutes != 1 else ''}"
    
    except Exception:
        return None
