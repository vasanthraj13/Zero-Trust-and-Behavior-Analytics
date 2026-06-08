"""Initialize database with seed data."""
from app.db.base import SessionLocal, User as UserModel, Base, engine
import hashlib

def hash_password_simple(password: str) -> str:
    """Simple hash for development - not production-safe."""
    return hashlib.sha256(password.encode()).hexdigest()

def init_db():
    """Create tables and add seed data."""
    Base.metadata.drop_all(bind=engine)  # Drop existing tables
    Base.metadata.create_all(bind=engine)  # Recreate tables
    
    db = SessionLocal()
    
    # Create users
    users = [
        UserModel(
            username="admin",
            email="admin@example.com",
            hashed_password=hash_password_simple("password"),
            full_name="Administrator",
            role="admin",
            is_active=True
        ),
        UserModel(
            username="ajay",
            email="ajay@example.com",
            hashed_password=hash_password_simple("password"),
            full_name="Ajay kumar",
            role="user",
            is_active=True
        ),
        UserModel(
            username="joel",
            email="joel@example.com",
            hashed_password=hash_password_simple("password"),
            full_name="Joel rox",
            role="user",
            is_active=True
        ),
    ]
    
    for user in users:
        db.add(user)
    
    db.commit()
    db.close()
    print("✓ Database initialized with seed data")
    print("  - admin / password (admin user)")
    print("  - ajay / password (regular user)")
    print("  - joel / password (regular user)")

if __name__ == "__main__":
    init_db()