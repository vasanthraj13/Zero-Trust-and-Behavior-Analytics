from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..db.base import SessionLocal, Session as SessionModel, Activity as ActivityModel, User as UserModel
from ..ml.anomaly import calculate_anomaly_score, detect_anomalies, update_session_risk
from datetime import datetime, timedelta

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/score")
def get_behavior_score(token: str = None, db: Session = Depends(get_db)):
    """Get behavior/anomaly score for a user session."""
    if not token:
        raise HTTPException(status_code=401, detail="Token required")
    
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = db.query(UserModel).filter(UserModel.id == session.user_id).first()
    
    # Get recent activities (last 24 hours)
    cutoff = datetime.utcnow() - timedelta(hours=24)
    activities = db.query(ActivityModel).filter(
        ActivityModel.session_id == session.id,
        ActivityModel.timestamp >= cutoff
    ).all()
    
    activity_list = [
        {
            "action": a.action,
            "resource": a.resource,
            "timestamp": a.timestamp,
            "status": a.status
        }
        for a in activities
    ]
    
    anomaly_result = detect_anomalies(user.id, session.id, activity_list, db)
    
    return {
        "user_id": user.id,
        "session_id": session.id,
        "risk_score": session.risk_score,
        "anomalies_detected": anomaly_result["anomalies_detected"],
        "average_risk": anomaly_result["average_risk"],
        "recommendation": anomaly_result["recommendation"],
        "anomalies": anomaly_result["anomalies"]
    }

@router.get("/activities")
def get_activities(token: str = None, limit: int = 50, db: Session = Depends(get_db)):
    """Get recent activities for monitoring."""
    if not token:
        raise HTTPException(status_code=401, detail="Token required")
    
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = db.query(UserModel).filter(UserModel.id == session.user_id).first()
    
    if user.role == "admin":
        # Admin sees all activities
        activities = db.query(ActivityModel).order_by(ActivityModel.timestamp.desc()).limit(limit).all()
    else:
        # User sees only their activities
        activities = db.query(ActivityModel).filter(
            ActivityModel.user_id == user.id
        ).order_by(ActivityModel.timestamp.desc()).limit(limit).all()
    
    return {
        "activities": [
            {
                "id": a.id,
                "user_id": a.user_id,
                "session_id": a.session_id,
                "action": a.action,
                "resource": a.resource,
                "status": a.status,
                "timestamp": a.timestamp.isoformat() if a.timestamp else None,
                "metadata": a.metadata
            }
            for a in activities
        ]
    }
