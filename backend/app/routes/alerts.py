from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..db.base import SessionLocal, Alert as AlertModel, Session as SessionModel, User as UserModel
from datetime import datetime

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class AlertCreate(BaseModel):
    user_id: int
    session_id: int = None
    alert_type: str
    severity: str
    message: str
    data: dict = {}

@router.get("/recent")
def recent_alerts(token: str = None, limit: int = 20, db: Session = Depends(get_db)):
    """Get recent alerts."""
    if not token:
        raise HTTPException(status_code=401, detail="Token required")
    
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = db.query(UserModel).filter(UserModel.id == session.user_id).first()
    
    if user.role == "admin":
        # Admin sees all alerts
        alerts = db.query(AlertModel).order_by(AlertModel.created_at.desc()).limit(limit).all()
    else:
        # User sees only their alerts
        alerts = db.query(AlertModel).filter(
            AlertModel.user_id == user.id
        ).order_by(AlertModel.created_at.desc()).limit(limit).all()
    
    return {
        "alerts": [
            {
                "id": a.id,
                "user_id": a.user_id,
                "session_id": a.session_id,
                "alert_type": a.alert_type,
                "severity": a.severity,
                "message": a.message,
                "created_at": a.created_at.isoformat() if a.created_at else None,
                "is_acknowledged": a.is_acknowledged,
                "data": a.data
            }
            for a in alerts
        ]
    }

@router.post("/create")
def create_alert(alert: AlertCreate, token: str = None, db: Session = Depends(get_db)):
    """Create a new alert."""
    if not token:
        raise HTTPException(status_code=401, detail="Token required")
    
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = db.query(UserModel).filter(UserModel.id == session.user_id).first()
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can create alerts")
    
    new_alert = AlertModel(
        user_id=alert.user_id,
        session_id=alert.session_id,
        alert_type=alert.alert_type,
        severity=alert.severity,
        message=alert.message,
        data=alert.data,
        created_at=datetime.utcnow()
    )
    db.add(new_alert)
    db.commit()
    db.refresh(new_alert)
    
    return {"id": new_alert.id, "status": "created"}

@router.post("/{alert_id}/acknowledge")
def acknowledge_alert(alert_id: int, token: str = None, db: Session = Depends(get_db)):
    """Acknowledge an alert."""
    if not token:
        raise HTTPException(status_code=401, detail="Token required")
    
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    alert = db.query(AlertModel).filter(AlertModel.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.is_acknowledged = True
    db.commit()
    
    return {"id": alert.id, "is_acknowledged": True}
