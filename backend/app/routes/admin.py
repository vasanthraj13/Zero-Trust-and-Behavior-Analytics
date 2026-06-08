from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..db.base import SessionLocal, User as UserModel, Session as SessionModel, Activity as ActivityModel, Alert as AlertModel
from datetime import datetime, timedelta
import json

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/users")
def list_all_users(token: str = None, db: Session = Depends(get_db)):
    """Admin: List all users with risk summary."""
    if not token:
        raise HTTPException(status_code=401, detail="Token required")
    
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    admin = db.query(UserModel).filter(UserModel.id == session.user_id).first()
    if admin.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can view all users")
    
    users = db.query(UserModel).all()
    result = []
    
    for user in users:
        # Get active sessions
        active_sessions = db.query(SessionModel).filter(
            SessionModel.user_id == user.id,
            SessionModel.is_active == True
        ).all()
        
        # Get recent alerts
        cutoff = datetime.utcnow() - timedelta(hours=24)
        recent_alerts = db.query(AlertModel).filter(
            AlertModel.user_id == user.id,
            AlertModel.created_at >= cutoff
        ).all()
        
        # Get highest risk score
        max_risk = max([s.risk_score for s in active_sessions], default=0.0)
        
        result.append({
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
            "is_active": user.is_active,
            "is_blacklisted": user.is_blacklisted,
            "active_sessions": len(active_sessions),
            "max_risk_score": max_risk,
            "recent_alerts": len(recent_alerts),
            "created_at": user.created_at
        })
    
    return {"users": result}

@router.get("/dashboard")
def admin_dashboard(token: str = None, db: Session = Depends(get_db)):
    """Admin dashboard summary with GeoIP and pattern analytics."""
    if not token:
        raise HTTPException(status_code=401, detail="Token required")
    
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    admin = db.query(UserModel).filter(UserModel.id == session.user_id).first()
    if admin.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can access admin dashboard")
    
    # Count stats
    total_users = db.query(UserModel).count()
    active_sessions = db.query(SessionModel).filter(SessionModel.is_active == True).count()
    blacklisted_users = db.query(UserModel).filter(UserModel.is_blacklisted == True).count()
    
    # Recent alerts
    cutoff_24h = datetime.utcnow() - timedelta(hours=24)
    critical_alerts = db.query(AlertModel).filter(
        AlertModel.severity == "critical",
        AlertModel.created_at >= cutoff_24h
    ).count()
    
    high_alerts = db.query(AlertModel).filter(
        AlertModel.severity == "high",
        AlertModel.created_at >= cutoff_24h
    ).count()
    
    # Get high-risk sessions
    high_risk_sessions = db.query(SessionModel).filter(
        SessionModel.is_active == True,
        SessionModel.risk_score >= 0.7
    ).all()
    
    # Location analytics
    login_activities = db.query(ActivityModel).filter(
        ActivityModel.action == "login",
        ActivityModel.timestamp >= cutoff_24h
    ).all()
    
    unique_locations = set()
    suspicious_locations_list = []
    top_locations_dict = {}
    
    for activity in login_activities:
        try:
            ctx = json.loads(activity.context) if isinstance(activity.context, str) else activity.context
            if "location" in ctx:
                loc = ctx["location"]
                loc_key = (loc.get("country"), loc.get("city"))
                unique_locations.add(loc_key)
                
                # Collect suspicious locations
                suspicious = ctx.get("suspicious_locations", {})
                if any(suspicious.values()):
                    alert_type = None
                    if suspicious.get("new_country"):
                        alert_type = "new_country"
                    elif suspicious.get("impossible_travel"):
                        alert_type = "impossible_travel"
                    elif suspicious.get("vpn_detected"):
                        alert_type = "vpn_detected"
                    elif suspicious.get("multiple_countries_24h"):
                        alert_type = "multiple_countries"
                    
                    if alert_type:
                        suspicious_locations_list.append({
                            "country": loc.get("country"),
                            "city": loc.get("city"),
                            "user_id": activity.user_id,
                            "alert_type": alert_type,
                            "risk_level": "critical" if alert_type == "impossible_travel" else "high",
                            "timestamp": activity.timestamp.isoformat()
                        })
                
                # Track top locations
                loc_display = f"{loc.get('country')}, {loc.get('city')}"
                if loc_display not in top_locations_dict:
                    top_locations_dict[loc_display] = {
                        "country": loc.get("country"),
                        "city": loc.get("city"),
                        "isp": loc.get("isp"),
                        "login_count": 0,
                        "user_ids": set(),
                        "suspicious_count": 0
                    }
                
                top_locations_dict[loc_display]["login_count"] += 1
                top_locations_dict[loc_display]["user_ids"].add(activity.user_id)
                if any(suspicious.values()):
                    top_locations_dict[loc_display]["suspicious_count"] += 1
        except:
            pass
    
    # Suspicious patterns
    all_activities = db.query(ActivityModel).filter(
        ActivityModel.timestamp >= cutoff_24h
    ).all()
    
    suspicious_patterns_list = []
    
    for activity in all_activities:
        try:
            ctx = json.loads(activity.context) if isinstance(activity.context, str) else activity.context
            if "login_patterns" in ctx:
                patterns = ctx["login_patterns"]
                detected = [p for p, v in patterns.items() if v]
                
                for pattern in detected:
                    severity = "critical" if pattern in ["privilege_escalation_attempt", "bulk_data_access"] else "high" if pattern in ["multiple_failed_logins", "rapid_login_attempts"] else "medium"
                    
                    user = db.query(UserModel).filter(UserModel.id == activity.user_id).first()
                    suspicious_patterns_list.append({
                        "user_id": activity.user_id,
                        "username": user.username if user else f"User {activity.user_id}",
                        "pattern_type": pattern.replace("_", " ").lower(),
                        "severity": severity,
                        "details": f"Detected {pattern.replace('_', ' ')}",
                        "timestamp": activity.timestamp.isoformat()
                    })
        except:
            pass
    
    # Prepare top locations with user count and suspicious count
    top_locations = sorted(
        [
            {
                "country": v["country"],
                "city": v["city"],
                "isp": v["isp"],
                "login_count": v["login_count"],
                "user_count": len(v["user_ids"]),
                "suspicious_count": v["suspicious_count"]
            }
            for v in top_locations_dict.values()
        ],
        key=lambda x: x["login_count"],
        reverse=True
    )[:10]
    
    return {
        "total_users": total_users,
        "active_sessions": active_sessions,
        "blacklisted_users": blacklisted_users,
        "critical_alerts_24h": critical_alerts,
        "high_alerts_24h": high_alerts,
        "unique_locations_24h": len(unique_locations),
        "suspicious_locations_24h": len(set(f"{s['country']},{s['city']}" for s in suspicious_locations_list)),
        "suspicious_patterns_24h": len(set(f"{s['user_id']},{s['pattern_type']}" for s in suspicious_patterns_list)),
        "impossible_travel_24h": len([s for s in suspicious_locations_list if s["alert_type"] == "impossible_travel"]),
        "high_risk_sessions": [
            {
                "id": s.id,
                "user_id": s.user_id,
                "risk_score": s.risk_score,
                "started_at": s.started_at
            }
            for s in high_risk_sessions
        ],
        "suspicious_locations_details": suspicious_locations_list[:10],
        "suspicious_patterns_details": suspicious_patterns_list[:10],
        "top_locations": top_locations
    }

@router.post("/users/{user_id}/blacklist")
def blacklist_user(user_id: int, token: str = None, db: Session = Depends(get_db)):
    """Admin: Blacklist a user."""
    if not token:
        raise HTTPException(status_code=401, detail="Token required")
    
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    admin = db.query(UserModel).filter(UserModel.id == session.user_id).first()
    if admin.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can blacklist users")
    
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.is_blacklisted = True
    
    # Deactivate all user sessions
    db.query(SessionModel).filter(SessionModel.user_id == user_id).update(
        {"is_active": False}
    )
    
    db.commit()
    
    return {"user_id": user_id, "is_blacklisted": True}

@router.post("/sessions/{session_id}/terminate")
def terminate_session(session_id: int, token: str = None, db: Session = Depends(get_db)):
    """Admin: Terminate a session."""
    if not token:
        raise HTTPException(status_code=401, detail="Token required")
    
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    admin = db.query(UserModel).filter(UserModel.id == session.user_id).first()
    if admin.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can terminate sessions")
    
    target_session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not target_session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    target_session.is_active = False
    db.commit()
    
    return {"session_id": session_id, "is_active": False}

@router.post("/users/{user_id}/terminate")
def terminate_user(user_id: int, reason: str = "Security threat detected", token: str = None, db: Session = Depends(get_db)):
    """Admin: Terminate all sessions for a user and optionally blacklist."""
    if not token:
        raise HTTPException(status_code=401, detail="Token required")
    
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    admin = db.query(UserModel).filter(UserModel.id == session.user_id).first()
    if admin.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can terminate users")
    
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Deactivate all user sessions
    terminated_count = db.query(SessionModel).filter(
        SessionModel.user_id == user_id,
        SessionModel.is_active == True
    ).update({"is_active": False})
    
    # Log termination activity
    activity = ActivityModel(
        user_id=user_id,
        action="user_terminated_by_admin",
        status="terminated",
        context={
            "reason": reason,
            "terminated_by": admin.username,
            "sessions_terminated": terminated_count
        }
    )
    db.add(activity)
    db.commit()
    
    return {
        "user_id": user_id,
        "username": user.username,
        "sessions_terminated": terminated_count,
        "reason": reason,
        "timestamp": datetime.utcnow().isoformat()
    }

@router.get("/threats/realtime")
def get_realtime_threats(token: str = None, limit: int = 20, db: Session = Depends(get_db)):
    """Get real-time threat feed (last alerts and suspicious activities)."""
    if not token:
        raise HTTPException(status_code=401, detail="Token required")
    
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    admin = db.query(UserModel).filter(UserModel.id == session.user_id).first()
    if admin.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can access threat info")
    
    # Get recent alerts
    cutoff = datetime.utcnow() - timedelta(hours=24)
    
    alerts = db.query(AlertModel).filter(
        AlertModel.created_at >= cutoff
    ).order_by(AlertModel.created_at.desc()).limit(limit).all()
    
    # Get high-risk activities
    activities = db.query(ActivityModel).filter(
        ActivityModel.timestamp >= cutoff,
        ActivityModel.status.in_(["failed", "blocked", "suspicious"])
    ).order_by(ActivityModel.timestamp.desc()).limit(limit).all()
    
    threats = []
    
    # Add alerts
    for alert in alerts:
        threats.append({
            "id": f"alert_{alert.id}",
            "type": "alert",
            "severity": alert.severity,
            "title": alert.alert_type,
            "message": alert.message,
            "user_id": alert.user_id,
            "timestamp": alert.created_at.isoformat(),
            "details": alert.details
        })
    
    # Add suspicious activities
    for activity in activities:
        threats.append({
            "id": f"activity_{activity.id}",
            "type": "activity",
            "severity": "high" if activity.status == "blocked" else "medium",
            "title": f"{activity.action.replace('_', ' ').title()}",
            "message": f"User {activity.user_id} - {activity.action} ({activity.status})",
            "user_id": activity.user_id,
            "timestamp": activity.timestamp.isoformat(),
            "details": {"action": activity.action, "status": activity.status}
        })
    
    # Sort by timestamp
    threats.sort(key=lambda x: x["timestamp"], reverse=True)
    
    return {"threats": threats[:limit]}

@router.get("/analytics/risk")
def get_risk_analytics(token: str = None, db: Session = Depends(get_db)):
    """Get comprehensive risk analytics and metrics."""
    if not token:
        raise HTTPException(status_code=401, detail="Token required")
    
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    admin = db.query(UserModel).filter(UserModel.id == session.user_id).first()
    if admin.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can access analytics")
    
    cutoff_24h = datetime.utcnow() - timedelta(hours=24)
    cutoff_7d = datetime.utcnow() - timedelta(days=7)
    
    # Get all active sessions with risk distribution
    all_sessions = db.query(SessionModel).filter(SessionModel.is_active == True).all()
    
    risk_distribution = {
        "critical": 0,  # >= 0.8
        "high": 0,      # 0.6-0.79
        "medium": 0,    # 0.4-0.59
        "low": 0        # < 0.4
    }
    
    for s in all_sessions:
        if s.risk_score >= 0.8:
            risk_distribution["critical"] += 1
        elif s.risk_score >= 0.6:
            risk_distribution["high"] += 1
        elif s.risk_score >= 0.4:
            risk_distribution["medium"] += 1
        else:
            risk_distribution["low"] += 1
    
    # Threat trends
    alerts_24h = db.query(AlertModel).filter(
        AlertModel.created_at >= cutoff_24h
    ).all()
    
    alerts_7d = db.query(AlertModel).filter(
        AlertModel.created_at >= cutoff_7d
    ).all()
    
    # Alert severity breakdown
    severity_breakdown = {
        "critical": len([a for a in alerts_24h if a.severity == "critical"]),
        "high": len([a for a in alerts_24h if a.severity == "high"]),
        "medium": len([a for a in alerts_24h if a.severity == "medium"]),
        "low": len([a for a in alerts_24h if a.severity == "low"])
    }
    
    # User risk summary
    user_risks = []
    for user in db.query(UserModel).all():
        user_sessions = db.query(SessionModel).filter(
            SessionModel.user_id == user.id,
            SessionModel.is_active == True
        ).all()
        
        if user_sessions:
            avg_risk = sum(s.risk_score for s in user_sessions) / len(user_sessions)
            max_risk = max(s.risk_score for s in user_sessions)
            
            user_risks.append({
                "user_id": user.id,
                "username": user.username,
                "avg_risk": round(avg_risk, 3),
                "max_risk": round(max_risk, 3),
                "session_count": len(user_sessions),
                "risk_level": "critical" if max_risk >= 0.8 else "high" if max_risk >= 0.6 else "medium" if max_risk >= 0.4 else "low"
            })
    
    # Sort by max risk
    user_risks.sort(key=lambda x: x["max_risk"], reverse=True)
    
    # Activity metrics
    activities_24h = db.query(ActivityModel).filter(
        ActivityModel.timestamp >= cutoff_24h
    ).all()
    
    activity_breakdown = {}
    for activity in activities_24h:
        activity_breakdown[activity.action] = activity_breakdown.get(activity.action, 0) + 1
    
    return {
        "risk_distribution": risk_distribution,
        "severity_breakdown": severity_breakdown,
        "alerts_trend": {
            "alerts_24h": len(alerts_24h),
            "alerts_7d": len(alerts_7d),
            "trend": "increasing" if len(alerts_24h) > len(alerts_7d) / 7 else "stable"
        },
        "top_risk_users": user_risks[:10],
        "activity_breakdown": dict(sorted(activity_breakdown.items(), key=lambda x: x[1], reverse=True)[:5]),
        "total_sessions": len(all_sessions),
        "timestamp": datetime.utcnow().isoformat()
    }

@router.get("/users/{user_id}/details")
def get_user_details(user_id: int, token: str = None, db: Session = Depends(get_db)):
    """Get detailed user threat profile."""
    if not token:
        raise HTTPException(status_code=401, detail="Token required")
    
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    admin = db.query(UserModel).filter(UserModel.id == session.user_id).first()
    if admin.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can access user details")
    
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get user sessions and stats
    cutoff_24h = datetime.utcnow() - timedelta(hours=24)
    
    user_sessions = db.query(SessionModel).filter(
        SessionModel.user_id == user_id
    ).all()
    
    active_sessions = [s for s in user_sessions if s.is_active]
    
    # Get recent activities
    activities = db.query(ActivityModel).filter(
        ActivityModel.user_id == user_id,
        ActivityModel.timestamp >= cutoff_24h
    ).order_by(ActivityModel.timestamp.desc()).limit(20).all()
    
    # Get alerts
    alerts = db.query(AlertModel).filter(
        AlertModel.user_id == user_id,
        AlertModel.created_at >= cutoff_24h
    ).all()
    
    # Risk metrics
    max_risk = max([s.risk_score for s in user_sessions], default=0.0)
    avg_risk = sum([s.risk_score for s in user_sessions]) / len(user_sessions) if user_sessions else 0.0
    
    # Get location history from activities
    location_history = []
    for activity in activities:
        if activity.context and "location" in activity.context:
            loc = activity.context["location"]
            location_history.append({
                "country": loc.get("country"),
                "city": loc.get("city"),
                "ip_address": loc.get("ip_address"),
                "timestamp": activity.timestamp.isoformat(),
                "action": activity.action,
                "risk_score": activity.context.get("risk_score", 0.0)
            })
    
    # Get pattern analysis - suspicious patterns detected
    suspicious_patterns = []
    for activity in activities:
        if activity.context and "patterns" in activity.context:
            patterns = activity.context["patterns"]
            for pattern in patterns:
                if pattern.get("suspicious", False):
                    suspicious_patterns.append({
                        "pattern_type": pattern.get("type"),
                        "description": pattern.get("description"),
                        "confidence": pattern.get("confidence", 0.0),
                        "timestamp": activity.timestamp.isoformat()
                    })
    
    # Get unique locations
    unique_locations = set()
    for loc in location_history:
        if loc["country"] and loc["city"]:
            unique_locations.add(f"{loc['country']}, {loc['city']}")
    
    return {
        "user_id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role,
        "is_blacklisted": user.is_blacklisted,
        "risk_profile": {
            "max_risk": round(max_risk, 3),
            "avg_risk": round(avg_risk, 3),
            "risk_level": "critical" if max_risk >= 0.8 else "high" if max_risk >= 0.6 else "medium" if max_risk >= 0.4 else "low"
        },
        "session_info": {
            "total_sessions": len(user_sessions),
            "active_sessions": len(active_sessions),
            "inactive_sessions": len(user_sessions) - len(active_sessions)
        },
        "location_info": {
            "unique_locations": len(unique_locations),
            "location_history": location_history[-10:],  # Last 10 locations
            "recent_countries": list(set([loc["country"] for loc in location_history[-20:] if loc["country"]]))[:5]
        },
        "pattern_analysis": {
            "suspicious_patterns_detected": len(suspicious_patterns),
            "recent_suspicious_patterns": suspicious_patterns[-5:]  # Last 5 suspicious patterns
        },
        "recent_activities": [
            {
                "id": a.id,
                "action": a.action,
                "status": a.status,
                "timestamp": a.timestamp.isoformat()
            }
            for a in activities
        ],
        "alerts": [
            {
                "id": a.id,
                "alert_type": a.alert_type,
                "severity": a.severity,
                "message": a.message,
                "timestamp": a.created_at.isoformat()
            }
            for a in alerts
        ]
    }
