"""
Encryption and Decryption Module using AES-256 and SHA-256
"""
import secrets
import hashlib
from base64 import b64encode, b64decode
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding
from typing import Tuple


class EncryptionService:
    """
    Handles all encryption and decryption operations
    Uses AES-256 in CBC mode with PKCS7 padding
    """
    
    def __init__(self, master_key: str):
        """
        Initialize encryption service with master key
        
        Args:
            master_key: 32-byte base key for key derivation
        """
        self.master_key = master_key.encode() if isinstance(master_key, str) else master_key
    
    @staticmethod
    def generate_aes_key() -> bytes:
        """
        Generate a secure random AES-256 key (32 bytes)
        
        Returns:
            32-byte random key
        """
        return secrets.token_bytes(32)
    
    @staticmethod
    def generate_access_code(length: int = 12) -> str:
        """
        Generate a secure random access code
        
        Args:
            length: Length of the access code
            
        Returns:
            URL-safe random string
        """
        return secrets.token_urlsafe(length)[:length]
    
    @staticmethod
    def calculate_sha256(data: bytes) -> str:
        """
        Calculate SHA-256 hash of data
        
        Args:
            data: Bytes to hash
            
        Returns:
            Hex string of hash
        """
        return hashlib.sha256(data).hexdigest()
    
    def encrypt_data(self, data: bytes) -> Tuple[bytes, bytes, bytes]:
        """
        Encrypt data using AES-256-CBC
        
        Args:
            data: Raw bytes to encrypt
            
        Returns:
            Tuple of (encrypted_data, aes_key, iv)
        """
        # Generate random AES key and IV
        aes_key = self.generate_aes_key()
        iv = secrets.token_bytes(16)  # AES block size is 16 bytes
        
        # Pad the data to AES block size
        padder = padding.PKCS7(128).padder()
        padded_data = padder.update(data) + padder.finalize()
        
        # Encrypt the data
        cipher = Cipher(
            algorithms.AES(aes_key),
            modes.CBC(iv),
            backend=default_backend()
        )
        encryptor = cipher.encryptor()
        encrypted_data = encryptor.update(padded_data) + encryptor.finalize()
        
        return encrypted_data, aes_key, iv
    
    def decrypt_data(self, encrypted_data: bytes, aes_key: bytes, iv: bytes) -> bytes:
        """
        Decrypt data using AES-256-CBC
        
        Args:
            encrypted_data: Encrypted bytes
            aes_key: AES key used for encryption
            iv: Initialization vector used for encryption
            
        Returns:
            Decrypted original data
        """
        # Decrypt the data
        cipher = Cipher(
            algorithms.AES(aes_key),
            modes.CBC(iv),
            backend=default_backend()
        )
        decryptor = cipher.decryptor()
        padded_data = decryptor.update(encrypted_data) + decryptor.finalize()
        
        # Unpad the data
        unpadder = padding.PKCS7(128).unpadder()
        data = unpadder.update(padded_data) + unpadder.finalize()
        
        return data
    
    def encrypt_text(self, text: str) -> Tuple[str, str, str]:
        """
        Encrypt text string
        
        Args:
            text: Plain text string
            
        Returns:
            Tuple of (base64_encrypted_text, base64_aes_key, base64_iv)
        """
        data = text.encode('utf-8')
        encrypted_data, aes_key, iv = self.encrypt_data(data)
        
        return (
            b64encode(encrypted_data).decode('utf-8'),
            b64encode(aes_key).decode('utf-8'),
            b64encode(iv).decode('utf-8')
        )
    
    def decrypt_text(self, encrypted_text: str, aes_key: str, iv: str) -> str:
        """
        Decrypt encrypted text string
        
        Args:
            encrypted_text: Base64 encoded encrypted text
            aes_key: Base64 encoded AES key
            iv: Base64 encoded IV
            
        Returns:
            Original plain text
        """
        encrypted_data = b64decode(encrypted_text)
        key_bytes = b64decode(aes_key)
        iv_bytes = b64decode(iv)
        
        decrypted_data = self.decrypt_data(encrypted_data, key_bytes, iv_bytes)
        return decrypted_data.decode('utf-8')
    
    def encrypt_file(self, file_data: bytes) -> Tuple[bytes, str, str]:
        """
        Encrypt file data
        
        Args:
            file_data: Raw file bytes
            
        Returns:
            Tuple of (encrypted_data, base64_aes_key, base64_iv)
        """
        encrypted_data, aes_key, iv = self.encrypt_data(file_data)
        
        return (
            encrypted_data,
            b64encode(aes_key).decode('utf-8'),
            b64encode(iv).decode('utf-8')
        )
    
    def decrypt_file(self, encrypted_data: bytes, aes_key: str, iv: str) -> bytes:
        """
        Decrypt encrypted file data
        
        Args:
            encrypted_data: Encrypted file bytes
            aes_key: Base64 encoded AES key
            iv: Base64 encoded IV
            
        Returns:
            Original file data
        """
        key_bytes = b64decode(aes_key)
        iv_bytes = b64decode(iv)
        
        return self.decrypt_data(encrypted_data, key_bytes, iv_bytes)
