"""Anomaly detection for user behavior."""
import random
from datetime import datetime, timedelta

def calculate_anomaly_score(user_id: int, activity_type: str, timestamp: datetime, db_session=None) -> float:
    """
    Calculate anomaly score for a user activity (0.0 to 1.0).
    Higher score = more anomalous.
    """
    # In a real system, this would:
    # 1. Fetch user's historical activities
    # 2. Build baseline behavior profile
    # 3. Compare new activity against baseline
    # 4. Use ML models (isolation forest, autoencoder, etc.)
    
    # For demo: simple heuristics
    score = 0.0
    
    # Suspicious activities get higher scores
    suspicious_activities = {
        "admin_action": 0.4,
        "access_sensitive_resource": 0.3,
        "bulk_export": 0.5,
        "failed_login_attempts": 0.4,
        "unusual_time": 0.2,
        "new_device": 0.3,
        "vpn_disconnection": 0.2,
    }
    
    if activity_type in suspicious_activities:
        score += suspicious_activities[activity_type]
    
    # Add small random component for demo
    score += random.uniform(0.0, 0.1)
    
    # Cap at 1.0
    return min(1.0, score)

def detect_anomalies(user_id: int, session_id: int, activities: list, db_session=None) -> dict:
    """
    Detect anomalies in a user's recent activities.
    Returns dict with detected anomalies and recommended actions.
    """
    anomalies = []
    total_risk = 0.0
    
    for activity in activities:
        score = calculate_anomaly_score(user_id, activity.get("action", "unknown"), activity.get("timestamp"))
        if score > 0.5:
            anomalies.append({
                "activity": activity.get("action"),
                "score": score,
                "timestamp": activity.get("timestamp"),
                "reason": f"Suspicious activity detected with score {score:.2f}"
            })
        total_risk += score
    
    avg_risk = total_risk / len(activities) if activities else 0.0
    
    return {
        "anomalies_detected": len(anomalies),
        "average_risk": min(1.0, avg_risk),
        "anomalies": anomalies,
        "recommendation": "BLOCK" if avg_risk > 0.7 else "STEP_UP" if avg_risk > 0.5 else "ALLOW"
    }

def update_session_risk(session_id: int, new_activity_score: float, db_session=None):
    """Update session risk score based on new activity."""
    # Exponential moving average
    if db_session:
        from app.db.base import Session as SessionModel
        session = db_session.query(SessionModel).filter(SessionModel.id == session_id).first()
        if session:
            # EMA: new_risk = 0.7 * old_risk + 0.3 * new_activity
            session.risk_score = 0.7 * session.risk_score + 0.3 * new_activity_score
            db_session.commit()
    return session.risk_score if db_session else new_activity_score
