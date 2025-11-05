import hashlib
import bcrypt
from fastapi import HTTPException

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifica un password contra un hash bcrypt.
    Usa SHA-256 pre-hash si el password es largo.
    """
    if not isinstance(plain_password, str):
        plain_password = str(plain_password)
    password_bytes = plain_password.encode('utf-8')
    if len(password_bytes) > 72:
        sha256_hash = hashlib.sha256(password_bytes).hexdigest()
        password_to_check = sha256_hash.encode('utf-8')
    else:
        password_to_check = password_bytes
    
    return bcrypt.checkpw(password_to_check, hashed_password.encode('utf-8'))

def get_password_hash(password: str) -> str:
    """
    Hashea un password usando bcrypt directamente.
    Si el password excede 72 bytes, primero se aplica SHA-256.
    """
    try:
        if not isinstance(password, str):
            password = str(password)
        if not password:
            raise ValueError("Password cannot be empty")
        password_bytes = password.encode('utf-8')
        if len(password_bytes) > 72:
            sha256_hash = hashlib.sha256(password_bytes).hexdigest()
            password_to_hash = sha256_hash.encode('utf-8')
        else:
            password_to_hash = password_bytes
        
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_to_hash, salt)
        
        return hashed.decode('utf-8')
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error al hashear el password")