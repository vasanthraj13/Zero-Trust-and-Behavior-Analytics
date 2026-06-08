from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, JSON, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
import os

# SQLite for development (can switch to PostgreSQL in production)
# Calculate path: from app/db/base.py -> app -> backend -> zerotrust
backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
zerotrust_dir = os.path.dirname(backend_dir)
db_path = os.path.join(zerotrust_dir, "zt.db")
DATABASE_URL = f"sqlite:///{db_path}"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False}, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# ============ Models ============

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String, nullable=True)
    role = Column(String, default="user")  # "user" or "admin"
    is_active = Column(Boolean, default=True)
    is_blacklisted = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class Session(Base):
    __tablename__ = "sessions"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    token = Column(String, unique=True, index=True)
    started_at = Column(DateTime, default=datetime.utcnow)
    last_seen = Column(DateTime, default=datetime.utcnow)
    risk_score = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)

class Activity(Base):
    __tablename__ = "activities"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"), index=True)
    action = Column(String)  # "login", "access_resource", "logout", etc.
    resource = Column(String, nullable=True)
    status = Column(String)  # "success", "denied", etc.
    timestamp = Column(DateTime, default=datetime.utcnow)
    context = Column(JSON, default={})

class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=True)
    alert_type = Column(String)  # "anomaly", "high_risk", "suspicious_login", etc.
    severity = Column(String)  # "low", "medium", "high", "critical"
    message = Column(String)
    details = Column(JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow)
    is_acknowledged = Column(Boolean, default=False)

# Note: create_all() is called in init_db.py, not here to avoid conflicts on import

