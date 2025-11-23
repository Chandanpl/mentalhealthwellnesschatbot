import re
import hashlib
import secrets
from datetime import datetime, timezone
from typing import Dict, Any, Optional, List
import firebase_admin
from firebase_admin import auth as firebase_auth
from fastapi import HTTPException, status

def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password: str) -> Dict[str, Any]:
    """Validate password strength"""
    errors = []
    
    if len(password) < 8:
        errors.append("Password must be at least 8 characters long")
    
    if not re.search(r'[A-Z]', password):
        errors.append("Password must contain at least one uppercase letter")
    
    if not re.search(r'[a-z]', password):
        errors.append("Password must contain at least one lowercase letter")
    
    if not re.search(r'\d', password):
        errors.append("Password must contain at least one number")
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        errors.append("Password must contain at least one special character")
    
    return {
        "is_valid": len(errors) == 0,
        "errors": errors
    }

def generate_session_token() -> str:
    """Generate a secure session token"""
    return secrets.token_urlsafe(32)

def hash_password(password: str) -> str:
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def get_current_timestamp() -> str:
    """Get current timestamp in ISO format"""
    return datetime.now(timezone.utc).isoformat()

def verify_firebase_token(id_token: str) -> Dict[str, Any]:
    """Verify Firebase ID token and return user info"""
    try:
        # Check if Firebase auth is available
        if firebase_auth is None:
            # Development mode - return mock user
            return {
                "uid": "dev-user-123",
                "email": "dev@mindmate.com",
                "email_verified": True,
                "name": "Development User",
                "picture": None
            }
        
        decoded_token = firebase_auth.verify_id_token(id_token)
        return {
            "uid": decoded_token["uid"],
            "email": decoded_token.get("email"),
            "email_verified": decoded_token.get("email_verified", False),
            "name": decoded_token.get("name"),
            "picture": decoded_token.get("picture")
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}"
        )

def sanitize_text(text: str) -> str:
    """Sanitize user input text"""
    # Remove potentially harmful characters
    text = re.sub(r'[<>"\']', '', text)
    # Limit length
    return text[:1000] if len(text) > 1000 else text

def format_response(data: Any, message: str = "Success", status_code: int = 200) -> Dict[str, Any]:
    """Format API response"""
    return {
        "status": "success" if status_code < 400 else "error",
        "message": message,
        "data": data,
        "timestamp": get_current_timestamp()
    }

def validate_mood_score(score: int) -> bool:
    """Validate mood score (1-10)"""
    return isinstance(score, int) and 1 <= score <= 10

def validate_emotion_type(emotion: str) -> bool:
    """Validate emotion type"""
    valid_emotions = [
        "happy", "sad", "angry", "anxious", "calm", "excited", 
        "frustrated", "peaceful", "worried", "content", "neutral"
    ]
    return emotion.lower() in valid_emotions

def extract_keywords(text: str) -> List[str]:
    """Extract keywords from text for emotion analysis"""
    # Simple keyword extraction (can be enhanced with NLP libraries)
    words = re.findall(r'\b\w+\b', text.lower())
    # Filter out common words
    stop_words = {
        "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", 
        "of", "with", "by", "is", "are", "was", "were", "be", "been", "have", 
        "has", "had", "do", "does", "did", "will", "would", "could", "should"
    }
    return [word for word in words if word not in stop_words and len(word) > 2]

def calculate_mood_trend(mood_scores: List[int]) -> Dict[str, Any]:
    """Calculate mood trend from historical scores"""
    if not mood_scores:
        return {"trend": "stable", "average": 0, "change": 0}
    
    average = sum(mood_scores) / len(mood_scores)
    
    if len(mood_scores) < 2:
        return {"trend": "stable", "average": average, "change": 0}
    
    recent_avg = sum(mood_scores[-3:]) / min(3, len(mood_scores))
    older_avg = sum(mood_scores[:-3]) / max(1, len(mood_scores) - 3) if len(mood_scores) > 3 else average
    
    change = recent_avg - older_avg
    
    if change > 0.5:
        trend = "improving"
    elif change < -0.5:
        trend = "declining"
    else:
        trend = "stable"
    
    return {
        "trend": trend,
        "average": round(average, 1),
        "change": round(change, 1)
    }

def create_chat_message_id() -> str:
    """Generate unique chat message ID"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    random_suffix = secrets.token_hex(4)
    return f"msg_{timestamp}_{random_suffix}"

def validate_chat_message(message: str) -> Dict[str, Any]:
    """Validate chat message"""
    if not message or not message.strip():
        return {"is_valid": False, "error": "Message cannot be empty"}
    
    if len(message) > 2000:
        return {"is_valid": False, "error": "Message too long (max 2000 characters)"}
    
    return {"is_valid": True, "error": None}
