import hashlib, hmac, secrets
from datetime import datetime, timedelta
from fastapi import Depends, HTTPException, Request, Response
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import Session
from .db import Base, get_db

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class LoginSession(Base):
    __tablename__ = "login_sessions"
    id = Column(Integer, primary_key=True)
    token_hash = Column(String(64), unique=True, index=True, nullable=False)
    user_id = Column(Integer, nullable=False, index=True)
    expires_at = Column(DateTime, nullable=False)

COOKIE_NAME = "portfolio_session"

def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 180000).hex()
    return f"{salt}${digest}"

def verify_password(password: str, stored: str) -> bool:
    try:
        salt, digest = stored.split("$", 1)
        candidate = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 180000).hex()
        return hmac.compare_digest(candidate, digest)
    except Exception:
        return False

def issue_session(user: User, response: Response, db: Session):
    token = secrets.token_urlsafe(36)
    db.add(LoginSession(token_hash=hashlib.sha256(token.encode()).hexdigest(), user_id=user.id,
                        expires_at=datetime.utcnow()+timedelta(days=7)))
    db.commit()
    response.set_cookie(COOKIE_NAME, token, httponly=True, samesite="lax", secure=False, max_age=604800)

def current_user(request: Request, db: Session = Depends(get_db)) -> User:
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        raise HTTPException(401, "Please log in")
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    session = db.query(LoginSession).filter_by(token_hash=token_hash).first()
    if not session or session.expires_at < datetime.utcnow():
        raise HTTPException(401, "Session expired. Please log in again.")
    user = db.get(User, session.user_id)
    if not user:
        raise HTTPException(401, "Account not found")
    return user

def end_session(request: Request, response: Response, db: Session):
    token = request.cookies.get(COOKIE_NAME)
    if token:
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        db.query(LoginSession).filter_by(token_hash=token_hash).delete()
        db.commit()
    response.delete_cookie(COOKIE_NAME)
