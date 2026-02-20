#!/usr/bin/env python3
"""
Generate a secure master encryption key for the application
"""
import secrets

def generate_master_key():
    """Generate a 32-byte (256-bit) secure random key"""
    # Generate 32 random bytes
    key_bytes = secrets.token_bytes(32)
    
    # Convert to hex string for easy storage in .env
    key_hex = key_bytes.hex()
    
    return key_hex


if __name__ == "__main__":
    print("=" * 60)
    print("Master Encryption Key Generator")
    print("=" * 60)
    print()
    print("Generating secure 256-bit master encryption key...")
    print()
    
    master_key = generate_master_key()
    
    print("Your master encryption key:")
    print()
    print(f"  {master_key}")
    print()
    print("=" * 60)
    print("IMPORTANT:")
    print("1. Copy this key to your .env file as MASTER_ENCRYPTION_KEY")
    print("2. Keep this key secret and secure")
    print("3. Never commit this key to version control")
    print("4. If you lose this key, encrypted data cannot be recovered")
    print("=" * 60)
