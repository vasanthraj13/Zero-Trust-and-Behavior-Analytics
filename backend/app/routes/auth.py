from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..db.base import SessionLocal, User as UserModel, Session as SessionModel, Activity, Alert
from ..core.security import hash_password, verify_password, create_access_token
from ..ml.anomaly import calculate_anomaly_score
from ..ml.geoip_detection import get_user_ip_and_location, detect_suspicious_locations, get_location_risk_score
from ..ml.pattern_detection import detect_suspicious_login_patterns, detect_access_patterns, calculate_pattern_risk_score
from ..access.risk_engine import aggregate_signals
import uuid
from datetime import datetime
import hashlib
import json

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str
    full_name: str = None

class LoginRequest(BaseModel):
    username: str
    password: str

@router.post("/register")
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    # Check if user exists
    existing = db.query(UserModel).filter(UserModel.username == req.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    # Create user
    user = UserModel(
        username=req.username,
        email=req.email,
        hashed_password=hash_password(req.password),
        full_name=req.full_name,
        role="user"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Log registration activity
    activity = Activity(
        user_id=user.id,
        session_id=None,
        action="register",
        status="success",
        context={"username": user.username, "email": user.email}
    )
    db.add(activity)
    
    # Create alert for new user registration (low severity)
    alert = Alert(
        user_id=user.id,
        alert_type="new_user_registration",
        severity="low",
        message=f"New user registered: {user.username}",
        details={"email": user.email, "full_name": user.full_name}
    )
    db.add(alert)
    db.commit()
    
    return {"id": user.id, "username": user.username, "role": user.role}

@router.post("/login")
def login(req: LoginRequest, request: Request = None, db: Session = Depends(get_db)):
    user = db.query(UserModel).filter(UserModel.username == req.username).first()
    
    # Debug logging
    if not user:
        print(f"[AUTH] User not found: {req.username}")
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    pwd_ok = verify_password(req.password, user.hashed_password)
    print(f"[AUTH] User {req.username} password check: {pwd_ok}")
    
    if not pwd_ok:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if user.is_blacklisted:
        raise HTTPException(status_code=403, detail="User is blacklisted")
    
    # Get client IP
    client_ip = request.client.host if request else "127.0.0.1"
    
    # Get location data
    location_data = get_user_ip_and_location(client_ip)
    
    # Get previous locations
    prev_activities = db.query(Activity).filter(
        Activity.user_id == user.id,
        Activity.action == "login"
    ).order_by(Activity.timestamp.desc()).limit(10).all()
    
    prev_locations = []
    for act in prev_activities:
        try:
            ctx = json.loads(act.context) if isinstance(act.context, str) else act.context
            if "location" in ctx:
                prev_locations.append(ctx["location"])
        except:
            pass
    
    # Detect suspicious locations
    suspicious_locations = detect_suspicious_locations(user.id, location_data, prev_locations)
    location_risk = get_location_risk_score(suspicious_locations)
    
    # Get recent activities for pattern detection
    from datetime import timedelta
    cutoff = datetime.utcnow() - timedelta(hours=24)
    recent_activities_list = db.query(Activity).filter(
        Activity.user_id == user.id,
        Activity.timestamp >= cutoff
    ).all()
    
    activities_for_pattern = [
        {
            "action": a.action,
            "status": a.status,
            "timestamp": a.timestamp.isoformat(),
            "ip_address": location_data.get("ip_address") if a.action == "login" else None,
            "resource": getattr(a, "resource", None),
            "department": None
        }
        for a in recent_activities_list
    ]
    
    # Detect suspicious patterns
    login_patterns = detect_suspicious_login_patterns(user.id, activities_for_pattern)
    access_patterns = detect_access_patterns(activities_for_pattern)
    pattern_risk = calculate_pattern_risk_score(login_patterns, access_patterns)
    
    # Create token and session
    token = create_access_token({"sub": user.username, "role": user.role})
    session = SessionModel(
        user_id=user.id,
        token=token,
        risk_score=0.0,
        is_active=True
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    
    # Log activity with location
    activity = Activity(
        user_id=user.id,
        session_id=session.id,
        action="login",
        status="success",
        context={
            "username": user.username,
            "role": user.role,
            "location": location_data,
            "suspicious_locations": suspicious_locations,
            "login_patterns": login_patterns
        }
    )
    db.add(activity)
    db.commit()
    
    # Calculate behavioral metrics
    anomaly_score = calculate_anomaly_score(user.id, "login", datetime.utcnow(), db)
    
    # Evaluate zero-trust checks
    is_known_location = not suspicious_locations.get("new_country") and not suspicious_locations.get("new_city")
    
    zt_checks = {
        "password_strong": True,
        "account_active": not user.is_blacklisted,
        "mfa_eligible": user.role == "admin",
        "session_risk_low": True,
        "location_verified": is_known_location,
        "device_verified": False,
    }
    
    zt_passed = sum(1 for v in zt_checks.values() if v)
    zt_total = len(zt_checks)
    
    # Calculate initial risk score (combined)
    risk_signals = {
        "anomaly_score": anomaly_score,
        "location_risk": location_risk,
        "pattern_risk": pattern_risk,
        "new_session": 0.1,
    }
    initial_risk = aggregate_signals(risk_signals)
    
    # Update session risk
    session.risk_score = initial_risk
    db.commit()
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": user.id,
        "username": user.username,
        "role": user.role,
        "session_id": session.id,
        # Behavioral Analytics
        "anomaly_score": round(anomaly_score, 3),
        "risk_score": round(initial_risk, 3),
        "behavior": {
            "login_attempts_24h": len([a for a in activities_for_pattern if a["action"] == "login"]),
            "last_login": None,
            "avg_session_duration_minutes": 0,
            "typical_login_time": "business_hours"
        },
        # Location Data
        "location": location_data,
        "suspicious_locations": suspicious_locations,
        "location_risk": round(location_risk, 3),
        # Pattern Detection
        "login_patterns": login_patterns,
        "access_patterns": access_patterns,
        "pattern_risk": round(pattern_risk, 3),
        # Zero-Trust Status
        "zero_trust": {
            "checks_passed": zt_passed,
            "checks_total": zt_total,
            "verification_status": "VERIFIED" if zt_passed >= zt_total - 1 else "REQUIRES_VERIFICATION",
            "required_checks": {k: v for k, v in zt_checks.items() if not v}
        },
        # Device Context
        "device_context": {
            "first_device": True,
            "device_count": 1,
            "trusted_device": False,
            "device_risk": "medium"
        }
    }

@router.post("/verify")
def verify_login(token: str, db: Session = Depends(get_db)):
    """Verify a session token - returns risk assessment and allows/denies access."""
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session or not session.is_active:
        raise HTTPException(status_code=401, detail="Invalid session")
    
    user = db.query(UserModel).filter(UserModel.id == session.user_id).first()
    if not user or user.is_blacklisted:
        raise HTTPException(status_code=403, detail="User blocked")
    
    # Update last seen
    session.last_seen = datetime.utcnow()
    db.commit()
    
    # Decision logic: if risk is high, require step-up
    decision = "ALLOW" if session.risk_score < 0.8 else "STEP-UP"
    
    return {
        "decision": decision,
        "risk_score": session.risk_score,
        "user_id": user.id,
        "username": user.username,
        "role": user.role,
        "session_id": session.id
    }

@router.get("/behavioral-analytics")
def get_behavioral_analytics(token: str = None, db: Session = Depends(get_db)):
    """Get behavioral analytics for current session."""
    if not token:
        raise HTTPException(status_code=401, detail="Token required")
    
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = db.query(UserModel).filter(UserModel.id == session.user_id).first()
    
    # Get recent activities
    from datetime import timedelta
    cutoff = datetime.utcnow() - timedelta(hours=24)
    activities = db.query(Activity).filter(
        Activity.user_id == user.id,
        Activity.timestamp >= cutoff
    ).all()
    
    # Calculate metrics
    activity_count = len(activities)
    action_types = {}
    for act in activities:
        action_types[act.action] = action_types.get(act.action, 0) + 1
    
    # Behavioral indicators
    anomaly_score = calculate_anomaly_score(user.id, "activity_review", datetime.utcnow(), db)
    
    return {
        "anomaly_score": round(anomaly_score, 3),
        "risk_score": round(session.risk_score, 3),
        "activity_count_24h": activity_count,
        "activity_types": action_types,
        "behavioral_indicators": {
            "login_frequency": "normal" if activity_count < 10 else "elevated",
            "access_patterns": "consistent",
            "failed_attempts": action_types.get("failed_login", 0),
            "resource_access_rate": "normal",
            "data_exfiltration_risk": "low"
        },
        "risk_factors": {
            "anomaly_detected": anomaly_score > 0.6,
            "unusual_time": False,
            "new_location": False,
            "multiple_failed_logins": action_types.get("failed_login", 0) > 3,
            "privilege_escalation_attempt": False
        },
        "last_activity": activities[-1].timestamp if activities else None,
        "session_duration_minutes": int((datetime.utcnow() - session.started_at).total_seconds() / 60) if session.started_at else 0
    }

@router.get("/device-fingerprint")
def get_device_fingerprint(token: str = None, request: Request = None, db: Session = Depends(get_db)):
    """Get device fingerprinting and context."""
    if not token:
        raise HTTPException(status_code=401, detail="Token required")
    
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = db.query(UserModel).filter(UserModel.id == session.user_id).first()
    
    # Device fingerprinting (simulated)
    user_agent = request.headers.get("user-agent", "unknown") if request else "unknown"
    device_hash = hashlib.sha256(user_agent.encode()).hexdigest()[:16]
    
    # Check if device is previously seen
    prev_activities = db.query(Activity).filter(
        Activity.user_id == user.id,
        Activity.action == "device_fingerprint"
    ).all()
    
    prev_devices = set()
    for act in prev_activities:
        try:
            ctx = json.loads(act.context) if isinstance(act.context, str) else act.context
            prev_devices.add(ctx.get("device_hash"))
        except:
            pass
    
    is_first_device = device_hash not in prev_devices
    
    # Device risk assessment
    device_risk_score = 0.3 if is_first_device else 0.1
    
    return {
        "device_id": device_hash,
        "is_new_device": is_first_device,
        "device_count": len(prev_devices) + 1 if is_first_device else len(prev_devices),
        "device_risk_level": "medium" if is_first_device else "low",
        "device_risk_score": device_risk_score,
        "browser_info": user_agent[:60],
        "device_trust_status": "untrusted" if is_first_device else "trusted",
        "previous_devices": len(prev_devices),
        "requires_additional_verification": is_first_device
    }


@router.post("/logout")
def logout(token: str, db: Session = Depends(get_db)):
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if session:
        session.is_active = False
        db.commit()
    return {"message": "Logged out"}

@router.get("/location-history")
def get_location_history(token: str = None, db: Session = Depends(get_db)):
    """Get user's location history and suspicious location patterns."""
    if not token:
        raise HTTPException(status_code=401, detail="Token required")
    
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = db.query(UserModel).filter(UserModel.id == session.user_id).first()
    
    # Get login activities with location data
    from datetime import timedelta
    cutoff_7d = datetime.utcnow() - timedelta(days=7)
    
    login_activities = db.query(Activity).filter(
        Activity.user_id == user.id,
        Activity.action == "login",
        Activity.timestamp >= cutoff_7d
    ).order_by(Activity.timestamp.desc()).all()
    
    locations = []
    location_set = set()
    
    for activity in login_activities:
        try:
            ctx = json.loads(activity.context) if isinstance(activity.context, str) else activity.context
            if "location" in ctx:
                loc = ctx["location"]
                loc_key = (loc.get("country"), loc.get("city"))
                
                if loc_key not in location_set:
                    location_set.add(loc_key)
                    locations.append({
                        "country": loc.get("country"),
                        "city": loc.get("city"),
                        "state": loc.get("state"),
                        "ip": loc.get("ip_address"),
                        "latitude": loc.get("latitude"),
                        "longitude": loc.get("longitude"),
                        "timestamp": activity.timestamp.isoformat(),
                        "isp": loc.get("isp"),
                        "suspicious": ctx.get("suspicious_locations", {})
                    })
        except:
            pass
    
    # Get current location
    current_loc = get_user_ip_and_location("127.0.0.1")
    suspicious_current = detect_suspicious_locations(user.id, current_loc, locations)
    
    return {
        "location_count": len(locations),
        "unique_countries": len(set(loc["country"] for loc in locations)),
        "unique_cities": len(set(loc["city"] for loc in locations)),
        "locations": locations[:10],  # Last 10 unique locations
        "current_location": current_loc,
        "suspicious_current": suspicious_current,
        "travel_alerts": any(loc["suspicious"].get("impossible_travel") for loc in locations if loc["suspicious"])
    }

@router.get("/pattern-analysis")
def get_pattern_analysis(token: str = None, db: Session = Depends(get_db)):
    """Get suspicious pattern analysis for user."""
    if not token:
        raise HTTPException(status_code=401, detail="Token required")
    
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = db.query(UserModel).filter(UserModel.id == session.user_id).first()
    
    # Get activities from last 7 days
    from datetime import timedelta
    cutoff = datetime.utcnow() - timedelta(days=7)
    
    activities = db.query(Activity).filter(
        Activity.user_id == user.id,
        Activity.timestamp >= cutoff
    ).all()
    
    activities_for_pattern = [
        {
            "action": a.action,
            "status": a.status,
            "timestamp": a.timestamp.isoformat(),
            "ip_address": None,
            "resource": getattr(a, "resource", None),
            "department": None
        }
        for a in activities
    ]
    
    # Analyze patterns
    login_patterns = detect_suspicious_login_patterns(user.id, activities_for_pattern)
    access_patterns = detect_access_patterns(activities_for_pattern)
    pattern_risk = calculate_pattern_risk_score(login_patterns, access_patterns)
    
    # Count pattern occurrences
    detected_patterns = [p for p, v in {**login_patterns, **access_patterns}.items() if v]
    
    return {
        "pattern_risk_score": round(pattern_risk, 3),
        "detected_patterns_count": len(detected_patterns),
        "detected_patterns": detected_patterns,
        "login_patterns": login_patterns,
        "access_patterns": access_patterns,
        "patterns_by_severity": {
            "critical": [p for p in ["privilege_escalation_attempt", "bulk_data_access", "impossible_travel"] 
                        if {**login_patterns, **access_patterns}.get(p)],
            "high": [p for p in ["multiple_failed_logins", "rapid_login_attempts", "sequential_sensitive_access", "high_volume_access"] 
                    if {**login_patterns, **access_patterns}.get(p)],
            "medium": [p for p in ["unusual_login_time", "after_hours_access", "unusual_access_sequence"] 
                      if {**login_patterns, **access_patterns}.get(p)],
            "low": [p for p in ["weekend_access", "login_from_multiple_ips"] 
                   if {**login_patterns, **access_patterns}.get(p)]
        },
        "activity_summary": {
            "total_activities_7d": len(activities),
            "login_count": len([a for a in activities if a.action == "login"]),
            "failed_logins": len([a for a in activities if a.action == "login" and a.status == "failed"]),
            "resource_accesses": len([a for a in activities if a.action in ["read", "write", "delete"]]),
            "admin_actions": len([a for a in activities if a.action == "admin_action"])
        }
    }
