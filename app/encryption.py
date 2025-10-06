"""
Encryption utilities for securing sensitive data like camera credentials
"""
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import base64
import os
from typing import Optional

# This should be stored in environment variables in production
# For now, we'll use a key derived from a secret
SECRET_KEY = os.getenv("ENCRYPTION_SECRET", "your-secret-key-change-in-production-min-32-chars")

def get_encryption_key() -> bytes:
    """
    Generate a Fernet encryption key from the secret
    Uses PBKDF2 to derive a proper key from the secret
    """
    # Use a fixed salt for consistency (in production, store this securely)
    salt = b'nvr_encryption_salt_2024'
    
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
        backend=default_backend()
    )
    
    key = base64.urlsafe_b64encode(kdf.derive(SECRET_KEY.encode()))
    return key

# Global Fernet instance
_fernet: Optional[Fernet] = None

def get_fernet() -> Fernet:
    """Get or create the Fernet cipher instance"""
    global _fernet
    if _fernet is None:
        _fernet = Fernet(get_encryption_key())
    return _fernet

def encrypt_string(plaintext: str) -> str:
    """
    Encrypt a string and return base64-encoded ciphertext
    
    Args:
        plaintext: The string to encrypt
        
    Returns:
        Base64-encoded encrypted string
    """
    if not plaintext:
        return ""
    
    fernet = get_fernet()
    encrypted = fernet.encrypt(plaintext.encode('utf-8'))
    return encrypted.decode('utf-8')

def decrypt_string(ciphertext: str) -> str:
    """
    Decrypt a base64-encoded ciphertext back to plaintext
    
    Args:
        ciphertext: Base64-encoded encrypted string
        
    Returns:
        Decrypted plaintext string
    """
    if not ciphertext:
        return ""
    
    try:
        fernet = get_fernet()
        decrypted = fernet.decrypt(ciphertext.encode('utf-8'))
        return decrypted.decode('utf-8')
    except Exception as e:
        print(f"Decryption failed: {str(e)}")
        return ""

def encrypt_camera_credentials(username: str, password: str) -> dict:
    """
    Encrypt camera username and password
    
    Args:
        username: Camera username
        password: Camera password
        
    Returns:
        Dictionary with encrypted credentials
    """
    return {
        "username": encrypt_string(username),
        "password": encrypt_string(password)
    }

def decrypt_camera_credentials(encrypted_username: str, encrypted_password: str) -> dict:
    """
    Decrypt camera username and password
    
    Args:
        encrypted_username: Encrypted username
        encrypted_password: Encrypted password
        
    Returns:
        Dictionary with decrypted credentials
    """
    return {
        "username": decrypt_string(encrypted_username),
        "password": decrypt_string(encrypted_password)
    }

def build_rtsp_url(host: str, port: int, username: str, password: str, path: str) -> str:
    """
    Build RTSP URL from components (credentials are expected to be plaintext here)
    
    Args:
        host: Camera IP or hostname
        port: RTSP port (usually 554)
        username: Plaintext username
        password: Plaintext password
        path: Stream path (e.g., /stream1, /live, etc.)
        
    Returns:
        Complete RTSP URL
    """
    # URL encode special characters in password
    from urllib.parse import quote
    encoded_password = quote(password, safe='')
    encoded_username = quote(username, safe='')
    
    if not path.startswith('/'):
        path = '/' + path
    
    return f"rtsp://{encoded_username}:{encoded_password}@{host}:{port}{path}"

def mask_password(rtsp_url: str) -> str:
    """
    Mask the password in an RTSP URL for logging/display
    
    Args:
        rtsp_url: Full RTSP URL with credentials
        
    Returns:
        URL with password masked
    """
    import re
    # Pattern to match password in rtsp://username:password@host
    pattern = r'(rtsp://[^:]+:)([^@]+)(@.+)'
    return re.sub(pattern, r'\1****\3', rtsp_url)
