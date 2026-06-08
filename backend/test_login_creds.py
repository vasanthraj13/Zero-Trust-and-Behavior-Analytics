from app.db.base import SessionLocal, User
from app.core.security import verify_password
import requests

# Check database users
db = SessionLocal()

print("=" * 50)
print("USERS IN DATABASE")
print("=" * 50)
users = db.query(User).all()
for u in users:
    print(f"\nUsername: {u.username}")
    print(f"Role: {u.role}")
    print(f"Hash: {u.hashed_password[:20]}...")
    
    # Test password
    is_valid = verify_password("password", u.hashed_password)
    print(f"Password 'password' valid: {is_valid}")

db.close()

# Now test login via API
print("\n" + "=" * 50)
print("TESTING LOGIN VIA API")
print("=" * 50)

test_users = [
    ("admin", "password"),
    ("ajay", "password"),
    ("joel", "password"),
]

for username, password in test_users:
    try:
        response = requests.post(
            "http://127.0.0.1:8000/api/auth/login",
            json={"username": username, "password": password}
        )
        print(f"\n{username}:{password}")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Login successful!")
            print(f"  Role: {data.get('role')}")
            print(f"  Token: {data.get('access_token')[:30]}...")
        else:
            print(f"✗ Error: {response.json().get('detail')}")
    except Exception as e:
        print(f"Connection error: {e}")
