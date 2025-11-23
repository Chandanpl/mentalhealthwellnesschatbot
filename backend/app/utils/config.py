import os
import firebase_admin
from firebase_admin import credentials, auth, firestore
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Firebase configuration
FIREBASE_CREDENTIALS_PATH = os.getenv(
    "FIREBASE_CREDENTIALS_PATH", 
    "backend/app/credentials/serviceAccountKey.json"
)

# Initialize Firebase Admin SDK (optional for development)
auth = None
db = None

try:
    if not firebase_admin._apps and os.path.exists(FIREBASE_CREDENTIALS_PATH):
        cred = credentials.Certificate(FIREBASE_CREDENTIALS_PATH)
        firebase_admin.initialize_app(cred)
        
        # Get Firebase services
        auth = auth
        db = firestore.client()
        print("✅ Firebase initialized successfully")
    else:
        print("⚠️  Firebase not configured - running in development mode")
        print(f"   To enable Firebase, place your service account key at: {FIREBASE_CREDENTIALS_PATH}")
except Exception as e:
    print(f"⚠️  Firebase initialization failed: {str(e)}")
    print("   Running in development mode without Firebase")

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Application settings
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here")

# CORS settings
ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
]

# Database settings
FIRESTORE_COLLECTIONS = {
    "users": "users",
    "chats": "chats",
    "emotions": "emotions",
    "journal_entries": "journal_entries",
    "meditation_sessions": "meditation_sessions",
    "speech_transcriptions": "speech_transcriptions",
    "text_to_speech": "text_to_speech",
    "speech_emotions": "speech_emotions"
}

# Mock database for development
class MockDatabase:
    def __init__(self):
        self.data = {}
    
    def collection(self, name):
        if name not in self.data:
            self.data[name] = {}
        return MockCollection(self.data[name])
    
    def document(self, doc_id):
        return MockDocument(doc_id, self)

class MockCollection:
    def __init__(self, data):
        self.data = data
    
    def document(self, doc_id):
        return MockDocument(doc_id, self)
    
    def add(self, data):
        import uuid
        doc_id = str(uuid.uuid4())
        self.data[doc_id] = data
        return (None, MockDocument(doc_id, self))
    
    def where(self, field, op, value):
        return MockQuery(self.data, field, op, value)
    
    def order_by(self, field, direction="ASCENDING"):
        return self

class MockDocument:
    def __init__(self, doc_id, collection):
        self.id = doc_id
        self.collection = collection
    
    def get(self):
        return MockDocumentSnapshot(self.id, self.collection.data.get(self.id, {}))
    
    def set(self, data):
        self.collection.data[self.id] = data
    
    def update(self, data):
        if self.id in self.collection.data:
            self.collection.data[self.id].update(data)
    
    def delete(self):
        if self.id in self.collection.data:
            del self.collection.data[self.id]

class MockDocumentSnapshot:
    def __init__(self, doc_id, data):
        self.id = doc_id
        self._data = data
    
    @property
    def exists(self):
        return bool(self._data)
    
    def to_dict(self):
        return self._data

class MockQuery:
    def __init__(self, data, field, op, value):
        self.data = data
        self.field = field
        self.op = op
        self.value = value
        self._limit = None
        self._order_field = None
        self._order_direction = "ASCENDING"
    
    def where(self, field, op, value):
        # Simple AND logic for development
        return self
    
    def order_by(self, field, direction="ASCENDING"):
        self._order_field = field
        self._order_direction = direction
        return self
    
    def limit(self, count):
        self._limit = count
        return self
    
    def stream(self):
        # Simple mock implementation
        items = []
        for doc_id, data in self.data.items():
            if self._limit and len(items) >= self._limit:
                break
            items.append(MockDocument(doc_id, MockCollection(self.data)))
        return items

# Use mock database if Firebase is not available
if db is None:
    db = MockDatabase()
    print("📝 Using mock database for development")