from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from core.database import get_db
from services.auth_service import register_user, authenticate_user

router = APIRouter()

@router.post("/signup")
def signup(email: str, password: str, db: Session = Depends(get_db)):
    user = register_user(db, email, password)
    if not user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return {"message": "User created successfully"}


@router.post("/login")
def login(response: Response, email: str, password: str, db: Session = Depends(get_db)):
    token = authenticate_user(db, email, password)
    if not token:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        samesite="lax"
    )

    return {"message": "Login successful"}


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie("access_token")
    return {"message": "Logged out successfully"}