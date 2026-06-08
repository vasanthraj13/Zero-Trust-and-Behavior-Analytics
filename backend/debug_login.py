"""Debug login function."""
from app.db.base import SessionLocal, User as UserModel
from app.core.security import verify_password, hash_password
import hashlib

db = SessionLocal()
user = db.query(UserModel).filter(UserModel.username == "admin").first()

print(f"User found: {user is not None}")
if user:
    plain = "password"
    hashed_in_db = user.hashed_password
    
    print(f"\nPassword comparison:")
    print(f"  Plain password: {plain}")
    print(f"  Stored hash: {hashed_in_db}")
    
    # Test verify_password
    result = verify_password(plain, hashed_in_db)
    print(f"  verify_password result: {result}")
    
    # Manual test
    test_hash = hashlib.sha256(plain.encode()).hexdigest()
    print(f"  Manual hash: {test_hash}")
    print(f"  Match: {test_hash == hashed_in_db}")
    
    # Test with hmac
    import hmac
    result2 = hmac.compare_digest(test_hash, hashed_in_db)
    print(f"  hmac.compare_digest: {result2}")
    
db.close()
