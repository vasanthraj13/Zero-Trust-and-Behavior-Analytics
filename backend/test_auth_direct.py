"""Minimal test of the auth module."""
import sys
sys.path.insert(0, 'd:\\zerotrust\\backend')

from app.routes.auth import LoginRequest, login
from app.db.base import SessionLocal
from fastapi import Depends

# Simulate request
class MockRequest:
    username = "admin"
    password = "password"

# Get db  
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Call login
try:
    db = SessionLocal()
    result = login(MockRequest(), db)
    print("✓ Login succeeded:")
    print(f"  Token: {result['access_token'][:30]}...")
    print(f"  User: {result['username']} ({result['role']})")
except Exception as e:
    print(f"✗ Login failed: {e}")
finally:
    db.close()
