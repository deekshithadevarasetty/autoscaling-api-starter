# app/database.py
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DB_URL = os.getenv("DATABASE_URL", "sqlite:///./app.db")

engine = create_engine(
    DB_URL,
    pool_pre_ping=True,      # validate connections before using them
    pool_size=5,             # small pool is fine for demo
    max_overflow=10,
    connect_args={"check_same_thread": False} if DB_URL.startswith("sqlite") else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()