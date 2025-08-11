# app/main.py
import time
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import text
from .database import SessionLocal, Base, engine
from .models import User

app = FastAPI(title="Autoscaling API Demo")

class UserIn(BaseModel):
    name: str
    email: str

@app.on_event("startup")
def startup_init():
    # Wait for DB to be ready, then create tables
    attempts = 0
    while True:
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            break
        except Exception as e:
            attempts += 1
            if attempts > 30:
                raise RuntimeError(f"DB not ready after {attempts} attempts") from e
            time.sleep(2)  # backoff
    Base.metadata.create_all(bind=engine)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/")
def root():
    return {"message": "Hello from FastAPI on Kubernetes!"}

@app.post("/users")
def create_user(user: UserIn):
    db: Session = SessionLocal()
    try:
        existing = db.query(User).filter(User.email == user.email).first()
        if existing:
            raise HTTPException(status_code=409, detail="Email already exists")
        u = User(name=user.name, email=user.email)
        db.add(u)
        db.commit()
        db.refresh(u)
        return {"id": u.id, "name": u.name, "email": u.email}
    finally:
        db.close()

@app.get("/users")
def list_users(limit: int = 50, skip: int = 0):
    db: Session = SessionLocal()
    try:
        qs = db.query(User).offset(skip).limit(limit).all()
        return [{"id": u.id, "name": u.name, "email": u.email} for u in qs]
    finally:
        db.close()