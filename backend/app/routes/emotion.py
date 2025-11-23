from fastapi import APIRouter, HTTPException, Request, Depends
from fastapi.responses import JSONResponse
from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime, timedelta
import json

from ..services.emotion_service import emotion_service
from ..utils.helpers import verify_firebase_token, validate_emotion_type, validate_mood_score
from ..utils.config import db, FIRESTORE_COLLECTIONS

router = APIRouter()

# Pydantic models
class EmotionAnalysisRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000, description="Text to analyze for emotions")
    include_recommendations: Optional[bool] = Field(True, description="Include emotion-based recommendations")

class MoodEntryRequest(BaseModel):
    mood_score: int = Field(..., ge=1, le=10, description="Mood score from 1-10")
    emotion: Optional[str] = Field(None, description="Primary emotion")
    notes: Optional[str] = Field(None, max_length=500, description="Additional notes")
    activities: Optional[List[str]] = Field(None, description="Activities performed")

class EmotionHistoryRequest(BaseModel):
    days: Optional[int] = Field(7, ge=1, le=365, description="Number of days to retrieve")
    limit: Optional[int] = Field(50, ge=1, le=200, description="Maximum number of entries")

# Dependency to verify Firebase token
async def get_current_user(request: Request):
    """Extract and verify Firebase token from request headers"""
    try:
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Missing or invalid authorization header")
        
        token = auth_header.split(" ")[1]
        user_info = verify_firebase_token(token)
        return user_info
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Authentication failed: {str(e)}")

@router.post("/analyze")
async def analyze_emotion(
    emotion_request: EmotionAnalysisRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Analyze emotion from text input
    """
    try:
        user_id = current_user["uid"]
        
        # Analyze emotion from text
        emotion_analysis = await emotion_service.analyze_emotion_from_text(emotion_request.text)
        
        # Get recommendations if requested
        recommendations = None
        if emotion_request.include_recommendations:
            recommendations = await emotion_service.get_emotion_recommendations(
                emotion_analysis.get("primary_emotion", "neutral"),
                emotion_analysis.get("intensity", "medium")
            )
        
        # Save emotion analysis to database
        emotion_data = {
            "user_id": user_id,
            "text_analyzed": emotion_request.text,
            "emotion_analysis": emotion_analysis,
            "recommendations": recommendations,
            "source": "text_analysis",
            "timestamp": datetime.now().isoformat()
        }
        
        await _save_emotion_data(emotion_data)
        
        return {
            "emotion_analysis": emotion_analysis,
            "recommendations": recommendations,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Emotion analysis failed: {str(e)}")

@router.post("/mood-entry")
async def create_mood_entry(
    mood_request: MoodEntryRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Create a new mood entry
    """
    try:
        user_id = current_user["uid"]
        
        # Validate emotion type if provided
        if mood_request.emotion and not validate_emotion_type(mood_request.emotion):
            raise HTTPException(status_code=400, detail="Invalid emotion type")
        
        # Create mood entry
        mood_data = {
            "user_id": user_id,
            "mood_score": mood_request.mood_score,
            "emotion": mood_request.emotion,
            "notes": mood_request.notes,
            "activities": mood_request.activities or [],
            "timestamp": datetime.now().isoformat()
        }
        
        # Save to database
        mood_ref = db.collection(FIRESTORE_COLLECTIONS["emotions"])
        doc_ref = mood_ref.add(mood_data)
        
        # Update user's mood history
        await _update_user_mood_history(user_id, mood_data)
        
        return {
            "message": "Mood entry created successfully",
            "mood_entry": mood_data,
            "entry_id": doc_ref[1].id,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create mood entry: {str(e)}")

@router.get("/history")
async def get_emotion_history(
    days: int = 7,
    limit: int = 50,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get emotion history for the current user
    """
    try:
        user_id = current_user["uid"]
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Query emotion history
        emotion_ref = db.collection(FIRESTORE_COLLECTIONS["emotions"])
        query = emotion_ref.where("user_id", "==", user_id)
        query = query.where("timestamp", ">=", start_date.isoformat())
        query = query.order_by("timestamp", direction="DESCENDING").limit(limit)
        
        docs = query.stream()
        
        emotion_history = []
        for doc in docs:
            emotion_data = doc.to_dict()
            emotion_history.append({
                "id": doc.id,
                "primary_emotion": emotion_data.get("primary_emotion"),
                "emotion_scores": emotion_data.get("emotion_scores", {}),
                "confidence": emotion_data.get("confidence", 0),
                "intensity": emotion_data.get("intensity", "medium"),
                "mood_score": emotion_data.get("mood_score"),
                "notes": emotion_data.get("notes"),
                "activities": emotion_data.get("activities", []),
                "source": emotion_data.get("source", "unknown"),
                "timestamp": emotion_data.get("timestamp")
            })
        
        return {
            "emotion_history": emotion_history,
            "total_entries": len(emotion_history),
            "date_range": {
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "days": days
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve emotion history: {str(e)}")

@router.get("/trends")
async def get_emotion_trends(
    days: int = 30,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get emotion trends analysis
    """
    try:
        user_id = current_user["uid"]
        
        # Get emotion data for trend analysis
        emotion_ref = db.collection(FIRESTORE_COLLECTIONS["emotions"])
        query = emotion_ref.where("user_id", "==", user_id)
        query = query.order_by("timestamp", direction="DESCENDING").limit(200)  # Get more data for trends
        
        docs = query.stream()
        
        emotion_data = []
        for doc in docs:
            emotion_data.append(doc.to_dict())
        
        # Analyze trends
        trend_analysis = await emotion_service.track_emotion_trends(user_id, emotion_data)
        
        # Calculate mood score trends
        mood_scores = [entry.get("mood_score") for entry in emotion_data if entry.get("mood_score")]
        mood_trend = _calculate_mood_trend(mood_scores)
        
        # Get emotion frequency
        emotion_frequency = _calculate_emotion_frequency(emotion_data)
        
        return {
            "trend_analysis": trend_analysis,
            "mood_trend": mood_trend,
            "emotion_frequency": emotion_frequency,
            "data_points": len(emotion_data),
            "analysis_period": f"{days} days",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to analyze emotion trends: {str(e)}")

@router.get("/recommendations")
async def get_emotion_recommendations(
    emotion: str,
    intensity: str = "medium",
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get recommendations based on emotion and intensity
    """
    try:
        # Validate emotion type
        if not validate_emotion_type(emotion):
            raise HTTPException(status_code=400, detail="Invalid emotion type")
        
        # Get recommendations
        recommendations = await emotion_service.get_emotion_recommendations(emotion, intensity)
        
        return recommendations
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get recommendations: {str(e)}")

@router.get("/summary")
async def get_emotion_summary(
    days: int = 7,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get emotion summary for the specified period
    """
    try:
        user_id = current_user["uid"]
        
        # Get recent emotion data
        emotion_ref = db.collection(FIRESTORE_COLLECTIONS["emotions"])
        query = emotion_ref.where("user_id", "==", user_id)
        query = query.order_by("timestamp", direction="DESCENDING").limit(100)
        
        docs = query.stream()
        
        emotion_data = []
        mood_scores = []
        
        for doc in docs:
            data = doc.to_dict()
            emotion_data.append(data)
            if data.get("mood_score"):
                mood_scores.append(data["mood_score"])
        
        # Calculate summary statistics
        summary = {
            "total_entries": len(emotion_data),
            "average_mood_score": round(sum(mood_scores) / len(mood_scores), 2) if mood_scores else 0,
            "most_common_emotion": _get_most_common_emotion(emotion_data),
            "emotion_distribution": _get_emotion_distribution(emotion_data),
            "recent_trend": _get_recent_trend(emotion_data),
            "wellness_score": _calculate_wellness_score(emotion_data),
            "period": f"{days} days",
            "timestamp": datetime.now().isoformat()
        }
        
        return summary
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate emotion summary: {str(e)}")

@router.delete("/entry/{entry_id}")
async def delete_emotion_entry(
    entry_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Delete a specific emotion entry
    """
    try:
        user_id = current_user["uid"]
        
        # Get the document to verify ownership
        emotion_ref = db.collection(FIRESTORE_COLLECTIONS["emotions"]).document(entry_id)
        doc = emotion_ref.get()
        
        if not doc.exists:
            raise HTTPException(status_code=404, detail="Emotion entry not found")
        
        doc_data = doc.to_dict()
        if doc_data.get("user_id") != user_id:
            raise HTTPException(status_code=403, detail="Not authorized to delete this entry")
        
        # Delete the document
        emotion_ref.delete()
        
        return {
            "message": "Emotion entry deleted successfully",
            "entry_id": entry_id,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete emotion entry: {str(e)}")

# Helper functions
async def _save_emotion_data(emotion_data: Dict[str, Any]):
    """Save emotion data to Firestore"""
    try:
        emotion_ref = db.collection(FIRESTORE_COLLECTIONS["emotions"])
        emotion_ref.add(emotion_data)
    except Exception as e:
        print(f"Failed to save emotion data: {str(e)}")

async def _update_user_mood_history(user_id: str, mood_data: Dict[str, Any]):
    """Update user's mood history in their profile"""
    try:
        user_ref = db.collection(FIRESTORE_COLLECTIONS["users"]).document(user_id)
        user_doc = user_ref.get()
        
        if user_doc.exists:
            user_data = user_doc.to_dict()
            mood_history = user_data.get("mood_history", [])
            
            # Add new mood entry
            mood_history.append({
                "mood_score": mood_data["mood_score"],
                "emotion": mood_data.get("emotion"),
                "timestamp": mood_data["timestamp"]
            })
            
            # Keep only last 100 entries
            if len(mood_history) > 100:
                mood_history = mood_history[-100:]
            
            # Update user document
            user_ref.update({"mood_history": mood_history})
        
    except Exception as e:
        print(f"Failed to update user mood history: {str(e)}")

def _calculate_mood_trend(mood_scores: List[int]) -> Dict[str, Any]:
    """Calculate mood trend from scores"""
    if not mood_scores:
        return {"trend": "no_data", "average": 0, "change": 0}
    
    average = sum(mood_scores) / len(mood_scores)
    
    if len(mood_scores) < 2:
        return {"trend": "stable", "average": round(average, 2), "change": 0}
    
    # Compare recent vs older scores
    recent_scores = mood_scores[:min(5, len(mood_scores))]
    older_scores = mood_scores[min(5, len(mood_scores)):min(10, len(mood_scores))]
    
    if not older_scores:
        return {"trend": "stable", "average": round(average, 2), "change": 0}
    
    recent_avg = sum(recent_scores) / len(recent_scores)
    older_avg = sum(older_scores) / len(older_scores)
    
    change = recent_avg - older_avg
    
    if change > 0.5:
        trend = "improving"
    elif change < -0.5:
        trend = "declining"
    else:
        trend = "stable"
    
    return {
        "trend": trend,
        "average": round(average, 2),
        "change": round(change, 2),
        "recent_average": round(recent_avg, 2),
        "older_average": round(older_avg, 2)
    }

def _calculate_emotion_frequency(emotion_data: List[Dict[str, Any]]) -> Dict[str, int]:
    """Calculate frequency of each emotion"""
    emotion_counts = {}
    
    for data in emotion_data:
        emotion = data.get("primary_emotion", "neutral")
        emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
    
    return emotion_counts

def _get_most_common_emotion(emotion_data: List[Dict[str, Any]]) -> str:
    """Get the most common emotion"""
    emotion_frequency = _calculate_emotion_frequency(emotion_data)
    return max(emotion_frequency, key=emotion_frequency.get) if emotion_frequency else "neutral"

def _get_emotion_distribution(emotion_data: List[Dict[str, Any]]) -> Dict[str, float]:
    """Get emotion distribution as percentages"""
    emotion_frequency = _calculate_emotion_frequency(emotion_data)
    total = sum(emotion_frequency.values())
    
    if total == 0:
        return {}
    
    return {emotion: round((count / total) * 100, 1) for emotion, count in emotion_frequency.items()}

def _get_recent_trend(emotion_data: List[Dict[str, Any]]) -> str:
    """Get recent emotion trend"""
    if len(emotion_data) < 2:
        return "insufficient_data"
    
    recent_emotions = [data.get("primary_emotion", "neutral") for data in emotion_data[:5]]
    older_emotions = [data.get("primary_emotion", "neutral") for data in emotion_data[5:10]]
    
    if not older_emotions:
        return "stable"
    
    # Simple trend analysis based on positive vs negative emotions
    positive_emotions = {"happy", "calm", "content", "excited", "peaceful"}
    
    recent_positive = sum(1 for emotion in recent_emotions if emotion in positive_emotions)
    older_positive = sum(1 for emotion in older_emotions if emotion in positive_emotions)
    
    recent_ratio = recent_positive / len(recent_emotions) if recent_emotions else 0
    older_ratio = older_positive / len(older_emotions) if older_emotions else 0
    
    if recent_ratio > older_ratio + 0.2:
        return "improving"
    elif recent_ratio < older_ratio - 0.2:
        return "declining"
    else:
        return "stable"

def _calculate_wellness_score(emotion_data: List[Dict[str, Any]]) -> float:
    """Calculate overall wellness score"""
    if not emotion_data:
        return 0.0
    
    # Weight different emotions
    emotion_weights = {
        "happy": 1.0,
        "calm": 0.9,
        "content": 0.8,
        "excited": 0.7,
        "peaceful": 0.9,
        "neutral": 0.5,
        "worried": -0.3,
        "anxious": -0.5,
        "sad": -0.7,
        "angry": -0.6,
        "frustrated": -0.4
    }
    
    total_score = 0
    total_weight = 0
    
    for data in emotion_data:
        emotion = data.get("primary_emotion", "neutral")
        weight = emotion_weights.get(emotion, 0)
        total_score += weight
        total_weight += 1
    
    if total_weight == 0:
        return 0.0
    
    # Normalize to 0-100 scale
    normalized_score = ((total_score / total_weight) + 1) * 50
    return round(max(0, min(100, normalized_score)), 1)
