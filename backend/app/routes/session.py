from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..db.base import SessionLocal, Session as SessionModel, Activity as ActivityModel, User as UserModel
from datetime import datetime
from typing import List

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class ActivityCreate(BaseModel):
    action: str
    resource: str = None
    status: str = "success"
    metadata: dict = {}

class SessionResponse(BaseModel):
    id: int
    user_id: int
    token: str
    started_at: datetime
    last_seen: datetime
    risk_score: float
    is_active: bool

@router.get("/list")
def list_sessions(token: str = None, db: Session = Depends(get_db)):
    """List active sessions for user or all (if admin)."""
    if not token:
        raise HTTPException(status_code=401, detail="Token required")
    
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = db.query(UserModel).filter(UserModel.id == session.user_id).first()
    
    if user.role == "admin":
        # Admin can see all sessions
        sessions = db.query(SessionModel).filter(SessionModel.is_active == True).all()
    else:
        # User can only see their own sessions
        sessions = db.query(SessionModel).filter(
            SessionModel.user_id == user.id,
            SessionModel.is_active == True
        ).all()
    
    return {
        "sessions": [
            {
                "id": s.id,
                "user_id": s.user_id,
                "started_at": s.started_at,
                "last_seen": s.last_seen,
                "risk_score": s.risk_score,
                "is_active": s.is_active
            }
            for s in sessions
        ]
    }

@router.get("/{session_id}")
def get_session(session_id: int, token: str = None, db: Session = Depends(get_db)):
    """Get session details."""
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    target_session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not target_session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Check permissions
    user = db.query(UserModel).filter(UserModel.id == session.user_id).first()
    if user.role != "admin" and target_session.user_id != user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    return {
        "id": target_session.id,
        "user_id": target_session.user_id,
        "started_at": target_session.started_at,
        "last_seen": target_session.last_seen,
        "risk_score": target_session.risk_score,
        "is_active": target_session.is_active
    }

@router.post("/activity")
def log_activity(session_id: int, activity: ActivityCreate, token: str = None, db: Session = Depends(get_db)):
    """Log user activity for anomaly detection."""
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    target_session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not target_session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Create activity record
    activity_record = ActivityModel(
        user_id=target_session.user_id,
        session_id=session_id,
        action=activity.action,
        resource=activity.resource,
        status=activity.status,
        metadata=activity.metadata,
        timestamp=datetime.utcnow()
    )
    db.add(activity_record)
    db.commit()
    db.refresh(activity_record)
    
    return {"id": activity_record.id, "status": "logged"}
