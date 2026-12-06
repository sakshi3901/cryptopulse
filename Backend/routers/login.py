from fastapi import APIRouter, HTTPException, Depends, Header
from services.auth_service import create_access_token
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from models.auth import User
from databases.connection import engine, get_db, Base
from schemas.auth import UserRegister, UserLogin
from jose import jwt, JWTError, ExpiredSignatureError
import os

router = APIRouter()

JWT_SECRET = os.getenv('SECRET_KEY')
ALGORITHM = os.getenv('ALGORITHM')

# Configure password hashing
pwd_context = CryptContext(schemes=["bcrypt"],deprecated="auto")

@router.post('/signup')
def register_user(data:UserRegister, db: Session = Depends(get_db)):

    # Check existing email
    existing_user = db.query(User).filter(
        User.email == data.email
    ).first()

    if existing_user:
        raise HTTPException(status_code=409, detail="Email already registered") 

    hashed_password = pwd_context.hash(data.password)

    new_user = User(email=data.email, password=hashed_password)

    # Save to database
    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        # Generate JWT token
        access_token = create_access_token(new_user.id)

        return {
            "message": "Registration successful",
            "access_token": access_token,
            "token_type": "bearer"
        }

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Registration failed")

@router.post('/login')
def login_user(data: UserLogin, db: Session = Depends(get_db)):

    # Find user by email 
    user = db.query(User).filter(User.email == data.email).first()

    # Check if user exists
    if not user:
        raise HTTPException(status_code=401, detail="Invalid Email or Password")

    # Verify Password
    if not pwd_context.verify(data.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid Email or Password") 

    # Generate JWT token
    access_token = create_access_token(user.id)

    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.get('/revalidate')
def revalidate_token(authorization: str = Header(None)):

    try:

        # Check authorization header
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="No token provided")

        token = authorization.split(" ", 1)[1]

        # Verify JWT
        payload = jwt.decode( token, JWT_SECRET, algorithms=[ALGORITHM])

        user_id = payload.get("sub")

        if not user_id:
            raise HTTPException( status_code=401, detail="Invalid token payload")

        # Generate JWT token
        access_token = create_access_token(user_id)

        return {
            "message": "successful",
            "access_token": access_token,
            "token_type": "bearer"
        }

    except Exception:
        raise HTTPException(status_code=500, detail="Registration failed")