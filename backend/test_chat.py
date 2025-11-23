import requests
import firebase_admin
from firebase_admin import auth, credentials
import json
import os

# Firebase initialization
SERVICE_ACCOUNT_PATH = os.path.join(os.path.dirname(__file__), "app/credentials/serviceAccountKey.json")
cred = credentials.Certificate(SERVICE_ACCOUNT_PATH)
firebase_admin.initialize_app(cred)

# Test user
TEST_EMAIL = "testuser@example.com"
TEST_PASSWORD = "password123"

try:
    user = auth.get_user_by_email(TEST_EMAIL)
except auth.UserNotFoundError:
    user = auth.create_user(email=TEST_EMAIL, password=TEST_PASSWORD)
    print(f"Created test user: {user.uid}")

# Generate custom token
custom_token = auth.create_custom_token(user.uid).decode("utf-8")

# Exchange custom token for ID token using Firebase Auth REST API
FIREBASE_API_KEY = "AIzaSyDlStSCpUD68kB164qzFJBure4_kFhxnhQ"  # from Firebase Console → Project Settings → Web API Key
rest_url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithCustomToken?key={FIREBASE_API_KEY}"

payload = {
    "token": custom_token,
    "returnSecureToken": True
}

res = requests.post(rest_url, json=payload)
id_token = res.json()["idToken"]  # this is what backend expects
print("✅ ID token obtained for test user")

# Call /api/chat/send
API_URL = "http://localhost:8000/api/chat/send"

chat_payload = {
    "message": "Hello MindMate AI!",
    "user_id": user.uid
}

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {id_token}"
}

response = requests.post(API_URL, headers=headers, data=json.dumps(chat_payload))

if response.status_code == 200:
    print("✅ Response from /api/chat/send:")
    print(response.json())
else:
    print(f"❌ Error {response.status_code}: {response.text}")
