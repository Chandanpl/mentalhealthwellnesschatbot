from fastapi import APIRouter, HTTPException, Request, Depends
from fastapi.responses import JSONResponse
from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime
import json

# from ..services.llm_service import llm_service
from ..services.emotion_service import emotion_service
from ..utils.helpers import verify_firebase_token, validate_chat_message, create_chat_message_id
from ..utils.config import db, FIRESTORE_COLLECTIONS

router = APIRouter()

# Pydantic models for request/response
class ChatMessage(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000, description="User's chat message")
    user_context: Optional[Dict[str, Any]] = Field(None, description="Additional user context")
    session_id: Optional[str] = Field(None, description="Chat session ID")

class ChatResponse(BaseModel):
    response: str
    message_id: str
    session_id: str
    emotion_analysis: Optional[Dict[str, Any]] = None
    timestamp: str

class ChatHistoryRequest(BaseModel):
    session_id: str
    limit: Optional[int] = Field(50, ge=1, le=100)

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

@router.post("/send", response_model=ChatResponse)
async def send_message(
    chat_message: ChatMessage,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Send a message to the AI chat companion
    """
    try:
        # -----------------------------
        # 1️⃣ Basic empty message check
        # -----------------------------
        if not chat_message.message or not chat_message.message.strip():
            raise HTTPException(status_code=400, detail="Message cannot be empty")

        user_id = current_user["uid"]
        
        # -----------------------------
        # 2️⃣ Validate message content
        # -----------------------------
        validation_result = validate_chat_message(chat_message.message)
        if not validation_result["is_valid"]:
            raise HTTPException(status_code=400, detail=validation_result["error"])
        
        # -----------------------------
        # 3️⃣ Generate session ID if not provided
        # -----------------------------
        session_id = chat_message.session_id or f"session_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # -----------------------------
        # 4️⃣ Get user context
        # -----------------------------
        user_context = await _get_user_context(user_id, chat_message.user_context)
        
        # -----------------------------
        # 5️⃣ Generate AI response
        # -----------------------------
        try:
            ai_response = await llm_service.generate_mental_health_response(
                chat_message.message, 
                user_context
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"AI service failed: {str(e)}")
        
        # -----------------------------
        # 6️⃣ Analyze emotion
        # -----------------------------
        emotion_analysis = await emotion_service.analyze_emotion_from_text(chat_message.message)
        
        # -----------------------------
        # 7️⃣ Create message ID
        # -----------------------------
        message_id = create_chat_message_id()
        
        # -----------------------------
        # 8️⃣ Save chat message
        # -----------------------------
        chat_data = {
            "message_id": message_id,
            "session_id": session_id,
            "user_id": user_id,
            "user_message": chat_message.message,
            "ai_response": ai_response["response"],
            "emotion_analysis": emotion_analysis,
            "user_context": user_context,
            "model_used": ai_response.get("model_used", "unknown"),
            "timestamp": datetime.now().isoformat()
        }
        
        await _save_chat_message(chat_data)
        await _update_user_emotion_history(user_id, emotion_analysis)
        
        # -----------------------------
        # 9️⃣ Return response
        # -----------------------------
        return ChatResponse(
            response=ai_response["response"],
            message_id=message_id,
            session_id=session_id,
            emotion_analysis=emotion_analysis,
            timestamp=chat_data["timestamp"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process chat message: {str(e)}")


@router.get("/history/{session_id}")
async def get_chat_history(
    session_id: str,
    limit: int = 50,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get chat history for a specific session
    """
    try:
        user_id = current_user["uid"]
        
        # Query chat history from Firestore
        chat_ref = db.collection(FIRESTORE_COLLECTIONS["chats"])
        query = chat_ref.where("session_id", "==", session_id).where("user_id", "==", user_id)
        query = query.order_by("timestamp", direction="DESCENDING").limit(limit)
        
        docs = query.stream()
        
        chat_history = []
        for doc in docs:
            chat_data = doc.to_dict()
            chat_history.append({
                "message_id": chat_data.get("message_id"),
                "user_message": chat_data.get("user_message"),
                "ai_response": chat_data.get("ai_response"),
                "emotion_analysis": chat_data.get("emotion_analysis"),
                "timestamp": chat_data.get("timestamp")
            })
        
        # Reverse to get chronological order
        chat_history.reverse()
        
        return {
            "session_id": session_id,
            "messages": chat_history,
            "total_messages": len(chat_history),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve chat history: {str(e)}")

@router.get("/sessions")
async def get_user_sessions(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get all chat sessions for the current user
    """
    try:
        user_id = current_user["uid"]
        
        # Query all sessions for user
        chat_ref = db.collection(FIRESTORE_COLLECTIONS["chats"])
        query = chat_ref.where("user_id", "==", user_id)
        
        docs = query.stream()
        
        sessions = {}
        for doc in docs:
            chat_data = doc.to_dict()
            session_id = chat_data.get("session_id")
            
            if session_id not in sessions:
                sessions[session_id] = {
                    "session_id": session_id,
                    "first_message": chat_data.get("timestamp"),
                    "last_message": chat_data.get("timestamp"),
                    "message_count": 0,
                    "emotions": []
                }
            
            # Update session info
            session_info = sessions[session_id]
            if chat_data.get("timestamp") < session_info["first_message"]:
                session_info["first_message"] = chat_data.get("timestamp")
            if chat_data.get("timestamp") > session_info["last_message"]:
                session_info["last_message"] = chat_data.get("timestamp")
            
            session_info["message_count"] += 1
            
            # Collect emotions
            emotion_analysis = chat_data.get("emotion_analysis", {})
            if emotion_analysis.get("primary_emotion"):
                session_info["emotions"].append(emotion_analysis["primary_emotion"])
        
        # Convert to list and sort by last message
        sessions_list = list(sessions.values())
        sessions_list.sort(key=lambda x: x["last_message"], reverse=True)
        
        return {
            "sessions": sessions_list,
            "total_sessions": len(sessions_list),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve user sessions: {str(e)}")

@router.delete("/session/{session_id}")
async def delete_chat_session(
    session_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Delete a specific chat session
    """
    try:
        user_id = current_user["uid"]
        
        # Query and delete all messages in the session
        chat_ref = db.collection(FIRESTORE_COLLECTIONS["chats"])
        query = chat_ref.where("session_id", "==", session_id).where("user_id", "==", user_id)
        
        docs = query.stream()
        deleted_count = 0
        
        for doc in docs:
            doc.reference.delete()
            deleted_count += 1
        
        return {
            "message": f"Session {session_id} deleted successfully",
            "deleted_messages": deleted_count,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete session: {str(e)}")

@router.get("/emotion-summary")
async def get_emotion_summary(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get emotion summary from chat history
    """
    try:
        user_id = current_user["uid"]
        
        # Get recent chat messages for emotion analysis
        chat_ref = db.collection(FIRESTORE_COLLECTIONS["chats"])
        query = chat_ref.where("user_id", "==", user_id).order_by("timestamp", direction="DESCENDING").limit(100)
        
        docs = query.stream()
        
        emotion_data = []
        for doc in docs:
            chat_data = doc.to_dict()
            emotion_analysis = chat_data.get("emotion_analysis")
            if emotion_analysis:
                emotion_data.append(emotion_analysis)
        
        # Analyze emotion trends
        trend_analysis = await emotion_service.track_emotion_trends(user_id, emotion_data)
        
        return {
            "emotion_summary": trend_analysis,
            "data_points": len(emotion_data),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate emotion summary: {str(e)}")

# Helper functions
async def _get_user_context(user_id: str, additional_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Get user context from database"""
    try:
        # Get user profile
        user_doc = db.collection(FIRESTORE_COLLECTIONS["users"]).document(user_id).get()
        user_data = user_doc.to_dict() if user_doc.exists else {}
        
        # Get recent emotions
        emotion_ref = db.collection(FIRESTORE_COLLECTIONS["emotions"])
        emotion_query = emotion_ref.where("user_id", "==", user_id).order_by("timestamp", direction="DESCENDING").limit(5)
        emotion_docs = emotion_query.stream()
        
        recent_emotions = []
        for doc in emotion_docs:
            emotion_data = doc.to_dict()
            recent_emotions.append(emotion_data.get("primary_emotion", "neutral"))
        
        # Get chat interaction count
        chat_ref = db.collection(FIRESTORE_COLLECTIONS["chats"])
        chat_query = chat_ref.where("user_id", "==", user_id)
        chat_docs = chat_query.stream()
        interaction_count = sum(1 for _ in chat_docs)
        
        context = {
            "user_id": user_id,
            "recent_emotions": recent_emotions,
            "interaction_count": interaction_count,
            "user_preferences": user_data.get("preferences", {}),
            "mood_history": user_data.get("mood_history", [])
        }
        
        # Add additional context if provided
        if additional_context:
            context.update(additional_context)
        
        return context
        
    except Exception as e:
        # Return minimal context if database query fails
        return {
            "user_id": user_id,
            "recent_emotions": [],
            "interaction_count": 0,
            "user_preferences": {},
            "mood_history": []
        }

async def _save_chat_message(chat_data: Dict[str, Any]):
    """Save chat message to Firestore"""
    try:
        chat_ref = db.collection(FIRESTORE_COLLECTIONS["chats"])
        chat_ref.add(chat_data)
    except Exception as e:
        print(f"Failed to save chat message: {str(e)}")
        # Don't raise exception to avoid breaking the chat flow

async def _update_user_emotion_history(user_id: str, emotion_analysis: Dict[str, Any]):
    """Update user's emotion history"""
    try:
        emotion_data = {
            "user_id": user_id,
            "primary_emotion": emotion_analysis.get("primary_emotion"),
            "emotion_scores": emotion_analysis.get("emotion_scores", {}),
            "confidence": emotion_analysis.get("confidence", 0),
            "intensity": emotion_analysis.get("intensity", "medium"),
            "source": "chat",
            "timestamp": datetime.now().isoformat()
        }
        
        emotion_ref = db.collection(FIRESTORE_COLLECTIONS["emotions"])
        emotion_ref.add(emotion_data)
        
    except Exception as e:
        print(f"Failed to update emotion history: {str(e)}")
        # Don't raise exception to avoid breaking the chat flow
