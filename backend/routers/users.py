#users.py
from fastapi import APIRouter, Depends, HTTPException,status
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm,OAuth2PasswordBearer
from datetime import timedelta
from ..database import get_db
from ..models import User
from ..schemas import UserCreate, UserOut,UserLogin
from ..auth import hash_password, verify_password,create_access_token,decode_access_token

from datetime import datetime
router = APIRouter(
    prefix="/users",
    tags=["users"]
)

@router.post("/register", response_model=UserOut)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed = hash_password(user.password)
    new_user = User(email=user.email, password=hashed,full_name=user.full_name,dob=user.dob,role=user.role,created_at=datetime.now())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login")
def login_user(user: UserLogin, db: Session = Depends(get_db)):
    logged_user = db.query(User).filter(User.email == user.email).first()

    # 🧠 fix: check logged_user, not user (since user is just the request body)
    if not logged_user or not verify_password(user.password, logged_user.password):
        raise HTTPException(status_code=400, detail="Invalid credentials")

    access_token = create_access_token({"sub": logged_user.email})

    # ✅ return id so frontend can store it
    return {
        "id": logged_user.id,
        "access_token": access_token,
        "token_type": "bearer",
        "full_name": logged_user.full_name,
        "email": logged_user.email
    }
