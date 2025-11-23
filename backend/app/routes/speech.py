from fastapi import APIRouter, HTTPException, Request, Depends, UploadFile, File, Form
from fastapi.responses import JSONResponse, FileResponse
from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime
import tempfile
import os
import base64

from ..services.speech_service import speech_service
from ..services.emotion_service import emotion_service
from ..utils.helpers import verify_firebase_token
from ..utils.config import db, FIRESTORE_COLLECTIONS

router = APIRouter()

# Pydantic models
class SpeechAnalysisRequest(BaseModel):
    audio_data: str = Field(..., description="Base64 encoded audio data")
    audio_format: str = Field("wav", description="Audio format (wav, mp3, m4a, flac)")
    include_emotion_analysis: Optional[bool] = Field(True, description="Include emotion analysis")

class TextToSpeechRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000, description="Text to convert to speech")
    voice: Optional[str] = Field("default", description="Voice to use for synthesis")
    speed: Optional[float] = Field(1.0, ge=0.5, le=2.0, description="Speech speed multiplier")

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

@router.post("/transcribe")
async def transcribe_audio(
    speech_request: SpeechAnalysisRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Transcribe audio to text and optionally analyze emotions
    """
    try:
        user_id = current_user["uid"]
        
        # Decode base64 audio data
        try:
            audio_data = base64.b64decode(speech_request.audio_data)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid base64 audio data: {str(e)}")
        
        # Validate audio file
        validation_result = speech_service.validate_audio_file(audio_data, f"audio.{speech_request.audio_format}")
        if not validation_result["valid"]:
            raise HTTPException(status_code=400, detail=validation_result["error"])
        
        # Transcribe audio
        transcription_result = await speech_service.transcribe_audio(
            audio_data, 
            speech_request.audio_format
        )
        
        if not transcription_result["success"]:
            raise HTTPException(status_code=500, detail=transcription_result["error"])
        
        transcribed_text = transcription_result["transcribed_text"]
        
        # Perform emotion analysis if requested
        emotion_analysis = None
        if speech_request.include_emotion_analysis and transcribed_text:
            emotion_analysis = await emotion_service.analyze_emotion_from_text(transcribed_text)
            
            # Get recommendations based on detected emotion
            recommendations = await emotion_service.get_emotion_recommendations(
                emotion_analysis.get("primary_emotion", "neutral"),
                emotion_analysis.get("intensity", "medium")
            )
            emotion_analysis["recommendations"] = recommendations
        
        # Save transcription to database
        transcription_data = {
            "user_id": user_id,
            "transcribed_text": transcribed_text,
            "emotion_analysis": emotion_analysis,
            "audio_format": speech_request.audio_format,
            "audio_duration": transcription_result.get("duration", 0),
            "confidence": transcription_result.get("confidence", 0),
            "source": "speech_transcription",
            "timestamp": datetime.now().isoformat()
        }
        
        await _save_transcription_data(transcription_data)
        
        return {
            "transcription": {
                "text": transcribed_text,
                "confidence": transcription_result.get("confidence", 0),
                "language": transcription_result.get("language", "en-US"),
                "duration": transcription_result.get("duration", 0)
            },
            "emotion_analysis": emotion_analysis,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Speech transcription failed: {str(e)}")

@router.post("/upload-transcribe")
async def upload_and_transcribe(
    file: UploadFile = File(...),
    include_emotion_analysis: bool = Form(True),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Upload audio file and transcribe it
    """
    try:
        user_id = current_user["uid"]
        
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        # Read file content
        audio_data = await file.read()
        
        # Get file extension
        file_extension = file.filename.split('.')[-1].lower()
        
        # Validate audio file
        validation_result = speech_service.validate_audio_file(audio_data, file.filename)
        if not validation_result["valid"]:
            raise HTTPException(status_code=400, detail=validation_result["error"])
        
        # Transcribe audio
        transcription_result = await speech_service.transcribe_audio(audio_data, file_extension)
        
        if not transcription_result["success"]:
            raise HTTPException(status_code=500, detail=transcription_result["error"])
        
        transcribed_text = transcription_result["transcribed_text"]
        
        # Perform emotion analysis if requested
        emotion_analysis = None
        if include_emotion_analysis and transcribed_text:
            emotion_analysis = await emotion_service.analyze_emotion_from_text(transcribed_text)
            
            # Get recommendations
            recommendations = await emotion_service.get_emotion_recommendations(
                emotion_analysis.get("primary_emotion", "neutral"),
                emotion_analysis.get("intensity", "medium")
            )
            emotion_analysis["recommendations"] = recommendations
        
        # Save transcription to database
        transcription_data = {
            "user_id": user_id,
            "filename": file.filename,
            "transcribed_text": transcribed_text,
            "emotion_analysis": emotion_analysis,
            "audio_format": file_extension,
            "file_size": len(audio_data),
            "audio_duration": transcription_result.get("duration", 0),
            "confidence": transcription_result.get("confidence", 0),
            "source": "file_upload",
            "timestamp": datetime.now().isoformat()
        }
        
        await _save_transcription_data(transcription_data)
        
        return {
            "transcription": {
                "text": transcribed_text,
                "confidence": transcription_result.get("confidence", 0),
                "language": transcription_result.get("language", "en-US"),
                "duration": transcription_result.get("duration", 0),
                "filename": file.filename
            },
            "emotion_analysis": emotion_analysis,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File transcription failed: {str(e)}")

@router.post("/text-to-speech")
async def text_to_speech(
    tts_request: TextToSpeechRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Convert text to speech
    """
    try:
        user_id = current_user["uid"]
        
        # Generate speech
        tts_result = await speech_service.text_to_speech(
            tts_request.text, 
            tts_request.voice
        )
        
        if not tts_result["success"]:
            raise HTTPException(status_code=500, detail=tts_result["error"])
        
        # Save TTS request to database
        tts_data = {
            "user_id": user_id,
            "text": tts_request.text,
            "voice": tts_request.voice,
            "speed": tts_request.speed,
            "audio_url": tts_result.get("audio_url"),
            "duration": tts_result.get("duration", 0),
            "text_length": len(tts_request.text),
            "timestamp": datetime.now().isoformat()
        }
        
        await _save_tts_data(tts_data)
        
        return {
            "audio_url": tts_result.get("audio_url"),
            "duration": tts_result.get("duration", 0),
            "voice_used": tts_request.voice,
            "text_length": len(tts_request.text),
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Text-to-speech failed: {str(e)}")

@router.get("/transcriptions")
async def get_transcription_history(
    limit: int = 20,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get user's transcription history
    """
    try:
        user_id = current_user["uid"]
        
        # Query transcription history
        transcription_ref = db.collection(FIRESTORE_COLLECTIONS["speech_transcriptions"])
        query = transcription_ref.where("user_id", "==", user_id)
        query = query.order_by("timestamp", direction="DESCENDING").limit(limit)
        
        docs = query.stream()
        
        transcriptions = []
        for doc in docs:
            transcription_data = doc.to_dict()
            transcriptions.append({
                "id": doc.id,
                "transcribed_text": transcription_data.get("transcribed_text"),
                "emotion_analysis": transcription_data.get("emotion_analysis"),
                "audio_format": transcription_data.get("audio_format"),
                "filename": transcription_data.get("filename"),
                "duration": transcription_data.get("audio_duration", 0),
                "confidence": transcription_data.get("confidence", 0),
                "source": transcription_data.get("source"),
                "timestamp": transcription_data.get("timestamp")
            })
        
        return {
            "transcriptions": transcriptions,
            "total_count": len(transcriptions),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve transcription history: {str(e)}")

@router.get("/supported-languages")
async def get_supported_languages():
    """
    Get list of supported languages for speech recognition
    """
    try:
        languages = await speech_service.get_supported_languages()
        return languages
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get supported languages: {str(e)}")

@router.get("/audio-info")
async def get_audio_info():
    """
    Get information about supported audio formats and limits
    """
    return {
        "supported_formats": speech_service.supported_formats,
        "max_file_size_mb": speech_service.max_file_size / (1024 * 1024),
        "max_duration_seconds": speech_service.max_duration,
        "recommended_formats": ["wav", "mp3"],
        "quality_recommendations": {
            "sample_rate": "16kHz or higher",
            "bit_depth": "16-bit or higher",
            "channels": "Mono or Stereo",
            "compression": "Lossless preferred for best accuracy"
        },
        "timestamp": datetime.now().isoformat()
    }

@router.delete("/transcription/{transcription_id}")
async def delete_transcription(
    transcription_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Delete a specific transcription
    """
    try:
        user_id = current_user["uid"]
        
        # Get the document to verify ownership
        transcription_ref = db.collection(FIRESTORE_COLLECTIONS["speech_transcriptions"]).document(transcription_id)
        doc = transcription_ref.get()
        
        if not doc.exists:
            raise HTTPException(status_code=404, detail="Transcription not found")
        
        doc_data = doc.to_dict()
        if doc_data.get("user_id") != user_id:
            raise HTTPException(status_code=403, detail="Not authorized to delete this transcription")
        
        # Delete the document
        transcription_ref.delete()
        
        return {
            "message": "Transcription deleted successfully",
            "transcription_id": transcription_id,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete transcription: {str(e)}")

@router.post("/analyze-speech-emotion")
async def analyze_speech_emotion(
    speech_request: SpeechAnalysisRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Analyze emotion from speech characteristics and transcribed text
    """
    try:
        user_id = current_user["uid"]
        
        # Decode base64 audio data
        try:
            audio_data = base64.b64decode(speech_request.audio_data)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid base64 audio data: {str(e)}")
        
        # Transcribe audio first
        transcription_result = await speech_service.transcribe_audio(
            audio_data, 
            speech_request.audio_format
        )
        
        if not transcription_result["success"]:
            raise HTTPException(status_code=500, detail=transcription_result["error"])
        
        transcribed_text = transcription_result["transcribed_text"]
        
        # Analyze speech emotion
        speech_emotion_result = await speech_service.analyze_speech_emotion(
            audio_data, 
            transcribed_text
        )
        
        if not speech_emotion_result["success"]:
            raise HTTPException(status_code=500, detail=speech_emotion_result["error"])
        
        # Save analysis to database
        analysis_data = {
            "user_id": user_id,
            "transcribed_text": transcribed_text,
            "speech_emotion_analysis": speech_emotion_result,
            "audio_format": speech_request.audio_format,
            "source": "speech_emotion_analysis",
            "timestamp": datetime.now().isoformat()
        }
        
        await _save_speech_emotion_data(analysis_data)
        
        return speech_emotion_result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Speech emotion analysis failed: {str(e)}")

# Helper functions
async def _save_transcription_data(transcription_data: Dict[str, Any]):
    """Save transcription data to Firestore"""
    try:
        transcription_ref = db.collection(FIRESTORE_COLLECTIONS["speech_transcriptions"])
        transcription_ref.add(transcription_data)
    except Exception as e:
        print(f"Failed to save transcription data: {str(e)}")

async def _save_tts_data(tts_data: Dict[str, Any]):
    """Save TTS data to Firestore"""
    try:
        tts_ref = db.collection(FIRESTORE_COLLECTIONS["text_to_speech"])
        tts_ref.add(tts_data)
    except Exception as e:
        print(f"Failed to save TTS data: {str(e)}")

async def _save_speech_emotion_data(analysis_data: Dict[str, Any]):
    """Save speech emotion analysis data to Firestore"""
    try:
        emotion_ref = db.collection(FIRESTORE_COLLECTIONS["speech_emotions"])
        emotion_ref.add(analysis_data)
    except Exception as e:
        print(f"Failed to save speech emotion data: {str(e)}")
