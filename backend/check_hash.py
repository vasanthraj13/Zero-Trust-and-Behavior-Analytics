from app.db.base import SessionLocal, User as UserModel
import hashlib

db = SessionLocal()
admin = db.query(UserModel).filter(UserModel.username == 'admin').first()
if admin:
    print('Admin user found:')
    print(f'  - Username: {admin.username}')
    print(f'  - Hashed password: {admin.hashed_password}')
    
    # Test hash
    test_hash = hashlib.sha256('password'.encode()).hexdigest()
    print(f'  - Test hash of "password": {test_hash}')
    print(f'  - Match: {admin.hashed_password == test_hash}')
else:
    print('Admin user not found')
db.close()
