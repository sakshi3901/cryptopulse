from jose import jwt, JWTError
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone
from fastapi import Header, HTTPException, WebSocket, WebSocketException, status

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
    # Check authorization header
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="No token provided")
    
    try:
        token = authorization.split(" ", 1)[1]
        payload = jwt.decode( token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload

    except (JWTError, ValueError):
        raise HTTPException( status_code=401, detail="Invalid or expired token")

async def verify_ws_jwt(websocket: WebSocket):

    authorization = websocket.headers.get("authorization")

    if not authorization:
        authorization = websocket.query_params.get("token")

    if not authorization:
        raise WebSocketException(
            code=status.WS_1008_POLICY_VIOLATION
        )

    if authorization.startswith("Bearer "):
        token = authorization.split(" ", 1)[1]
    else:
        token = authorization

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        return payload

    except (JWTError, ValueError):
        raise WebSocketException(
            code=status.WS_1008_POLICY_VIOLATION
        )