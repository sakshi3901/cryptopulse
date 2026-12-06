from jose import jwt, JWTError
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone
from fastapi import Header, HTTPException

load_dotenv()

GOOGLE_CLIENT_ID = os.getenv('google_client_id')
SECRET_KEY = os.getenv('SECRET_KEY')
ALGORITHM = os.getenv('ALGORITHM')
ACCESS_TOKEN_EXPIRE_MINUTES = 60

def create_access_token(user_id: int):
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "exp": expire
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return token


def verify_jwt(authorization: str = Header(None)):
    if not authorization:
        raise HTTPException( status_code=401, detail="Authorization token missing")

    try:
        scheme, token = authorization.split()

        if scheme.lower() != "bearer":
            raise ValueError("Invalid scheme")

        payload = jwt.decode( token, SECRET_KEY, algorithms=[ALGORITHM])

        return payload

    except (JWTError, ValueError):
        raise HTTPException( status_code=401, detail="Invalid or expired token")
    