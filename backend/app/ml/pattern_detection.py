"""Suspicious pattern detection for user behavior."""
from datetime import datetime, timedelta
from typing import Dict, List

def detect_suspicious_login_patterns(
    user_id: int,
    recent_activities: List[Dict],
    current_time: datetime = None
) -> Dict:
    """Detect suspicious login and access patterns."""
    
    if current_time is None:
        current_time = datetime.utcnow()
    
    patterns = {
        "multiple_failed_logins": False,
        "rapid_login_attempts": False,
        "unusual_login_time": False,
        "login_from_multiple_ips": False,
        "unusual_access_sequence": False,
        "after_hours_access": False,
        "weekend_access": False,
        "bulk_data_access": False,
        "privilege_escalation_attempt": False,
    }
    
    if not recent_activities:
        return patterns
    
    # Get activities from last 24h
    cutoff_24h = current_time - timedelta(hours=24)
    recent_24h = [a for a in recent_activities if 
                  datetime.fromisoformat(a.get("timestamp", "")) > cutoff_24h]
    
    # Get activities from last hour
    cutoff_1h = current_time - timedelta(hours=1)
    recent_1h = [a for a in recent_activities if 
                 datetime.fromisoformat(a.get("timestamp", "")) > cutoff_1h]
    
    # Check for multiple failed logins
    failed_logins = [a for a in recent_24h if a.get("action") == "login" and a.get("status") == "failed"]
    patterns["multiple_failed_logins"] = len(failed_logins) >= 3
    
    # Check for rapid login attempts (more than 5 in 1 hour)
    login_attempts = [a for a in recent_1h if a.get("action") == "login"]
    patterns["rapid_login_attempts"] = len(login_attempts) >= 5
    
    # Check for unusual login time (outside 6 AM - 10 PM)
    current_hour = current_time.hour
    patterns["unusual_login_time"] = current_hour < 6 or current_hour > 22
    patterns["after_hours_access"] = current_hour < 8 or current_hour > 18
    
    # Check for weekend access
    current_weekday = current_time.weekday()  # 5=Saturday, 6=Sunday
    patterns["weekend_access"] = current_weekday >= 5
    
    # Check for login from multiple IPs in short time
    ips = set(a.get("ip_address") for a in recent_1h if a.get("ip_address"))
    patterns["login_from_multiple_ips"] = len(ips) >= 2
    
    # Check for unusual access sequence (e.g., admin action right after login from new location)
    admin_actions = [a for a in recent_1h if a.get("action") in ["admin_action", "delete", "export"]]
    patterns["unusual_access_sequence"] = len(admin_actions) > 0 and len(recent_1h) <= 2
    
    # Check for bulk data access
    exports = [a for a in recent_24h if a.get("action") == "bulk_export"]
    patterns["bulk_data_access"] = len(exports) > 0
    
    # Check for privilege escalation attempt
    role_changes = [a for a in recent_24h if a.get("action") == "role_change"]
    patterns["privilege_escalation_attempt"] = len(role_changes) > 0
    
    return patterns

def detect_access_patterns(
    resource_access_history: List[Dict]
) -> Dict:
    """Detect unusual resource access patterns."""
    
    patterns = {
        "sequential_sensitive_access": False,
        "high_volume_access": False,
        "repeated_access_denial": False,
        "sensitive_resource_access": False,
        "cross_department_access": False,
    }
    
    if not resource_access_history:
        return patterns
    
    # Get accesses from last hour
    now = datetime.utcnow()
    cutoff = now - timedelta(hours=1)
    recent = [a for a in resource_access_history if 
              datetime.fromisoformat(a.get("timestamp", "")) > cutoff]
    
    # Check for sequential sensitive resource access
    sensitive_resources = ["database", "api_keys", "secrets", "credentials", "config"]
    sensitive_accesses = []
    for a in recent:
        resource = a.get("resource")
        if isinstance(resource, str) and any(sr in resource.lower() for sr in sensitive_resources):
            sensitive_accesses.append(a)
    patterns["sequential_sensitive_access"] = len(sensitive_accesses) >= 2
    
    # Check for high volume access (more than 50 in 1 hour)
    patterns["high_volume_access"] = len(recent) > 50
    
    # Check for repeated access denials
    denied = [a for a in recent if a.get("status") == "denied" or a.get("status") == "forbidden"]
    patterns["repeated_access_denial"] = len(denied) >= 3
    
    # Check for sensitive resource access
    patterns["sensitive_resource_access"] = len(sensitive_accesses) > 0
    
    # Check for cross-department access (simplified)
    departments = set(a.get("department") for a in recent if a.get("department"))
    patterns["cross_department_access"] = len(departments) >= 2
    
    return patterns

def calculate_pattern_risk_score(
    login_patterns: Dict,
    access_patterns: Dict
) -> float:
    """Calculate overall pattern risk score (0.0-1.0)."""
    
    risk_score = 0.0
    
    # Login pattern weights
    login_weights = {
        "multiple_failed_logins": 0.3,
        "rapid_login_attempts": 0.35,
        "unusual_login_time": 0.15,
        "login_from_multiple_ips": 0.3,
        "unusual_access_sequence": 0.25,
        "after_hours_access": 0.2,
        "weekend_access": 0.1,
        "bulk_data_access": 0.4,
        "privilege_escalation_attempt": 0.5,
    }
    
    # Access pattern weights
    access_weights = {
        "sequential_sensitive_access": 0.4,
        "high_volume_access": 0.3,
        "repeated_access_denial": 0.25,
        "sensitive_resource_access": 0.2,
        "cross_department_access": 0.15,
    }
    
    # Calculate login pattern risk
    for pattern, weight in login_weights.items():
        if login_patterns.get(pattern):
            risk_score += weight
    
    # Calculate access pattern risk
    for pattern, weight in access_weights.items():
        if access_patterns.get(pattern):
            risk_score += weight
    
    # Normalize to 0.0-1.0
    return min(1.0, risk_score / 2)  # Divide by 2 to normalize total weights

def get_pattern_description(patterns: Dict) -> str:
    """Get human-readable description of detected patterns."""
    detected = [p.replace("_", " ").title() for p, v in patterns.items() if v]
    
    if not detected:
        return "No suspicious patterns detected"
    
    if len(detected) == 1:
        return f"Detected: {detected[0]}"
    
    return f"Detected {len(detected)} suspicious patterns: {', '.join(detected[:3])}"
