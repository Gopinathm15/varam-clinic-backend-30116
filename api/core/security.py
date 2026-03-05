from typing import Optional
from jose import JWTError, jwt
from .config import settings

def verify_token(token: str) -> Optional[dict]:
    try:
        # Supabase signs JWTs with HS256 and the JWT secret found in settings->API
        payload = jwt.decode(
            token, 
            settings.SUPABASE_JWT_SECRET, 
            algorithms=["HS256"], 
            audience="authenticated"
        )
        return payload
    except JWTError:
        return None
