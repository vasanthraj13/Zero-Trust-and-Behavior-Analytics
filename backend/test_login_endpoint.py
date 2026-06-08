"""Test login endpoint."""
import requests
import json

try:
    response = requests.post(
        'http://localhost:8000/api/auth/login',
        json={'username': 'admin', 'password': 'password'},
        timeout=5
    )
    print('✓ Status:', response.status_code)
    data = response.json()
    print('✓ Response:', json.dumps(data, indent=2))
    
    if response.status_code == 200:
        print('\n✓ LOGIN SUCCESSFUL!')
        print('  Token:', data.get('access_token')[:20] + '...')
        print('  User:', data.get('username'), f"({data.get('role')})")
        print('  Session ID:', data.get('session_id'))
except Exception as e:
    print('✗ Error:', str(e))
