from app.core.security import verify_password, hash_password
import hashlib

# Test the verify function
plain_password = "password"
test_hash = hashlib.sha256(plain_password.encode()).hexdigest()

print(f"Plain password: {plain_password}")
print(f"Hash: {test_hash}")
print(f"verify_password result: {verify_password(plain_password, test_hash)}")

# Also test hash_password
hashed = hash_password(plain_password)
print(f"hash_password result: {hashed}")
print(f"Match: {hashed == test_hash}")
