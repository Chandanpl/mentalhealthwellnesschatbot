from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import os
from dotenv import load_dotenv
import firebase_admin
from firebase_admin import credentials

# Load environment variables
load_dotenv()

# ----------------------------
# Firebase Admin Initialization
# ----------------------------
SERVICE_ACCOUNT_PATH = os.path.join(os.path.dirname(__file__), "credentials/serviceAccountKey.json")

if os.path.exists(SERVICE_ACCOUNT_PATH):
    cred = credentials.Certificate(SERVICE_ACCOUNT_PATH)
    firebase_admin.initialize_app(cred)
    print("✅ Firebase Admin initialized")
else:
    print("⚠️ Firebase not configured - running in development mode")
    print("📝 Using mock database for development")

# ----------------------------
# Import routes
# ----------------------------
from .routes import auth, chat, emotion, speech, gemini_openai

# ----------------------------
# Initialize FastAPI app
# ----------------------------
app = FastAPI(
    title="MindMate API",
    description="AI-powered mental health companion API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# ----------------------------
# CORS middleware configuration
# ----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",  # Vite default port
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        # Add your production frontend URL here when deployed
    ],
    allow_credentials=True,
    allow_methods=["*"],  # GET, POST, PUT, DELETE, OPTIONS
    allow_headers=["*"],  # Allow all headers
)

# ----------------------------
# Include routers
# ----------------------------
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])
app.include_router(emotion.router, prefix="/api/emotion", tags=["Emotion Analysis"])
app.include_router(speech.router, prefix="/api/speech", tags=["Speech Processing"])
app.include_router(gemini_openai.router, prefix="/api/ai", tags=["AI Models"])

# ----------------------------
# Health check endpoints
# ----------------------------
@app.get("/")
async def root():
    return {"message": "MindMate API is running!", "status": "healthy"}

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "message": "MindMate API is operational",
        "version": "1.0.0"
    }

# ----------------------------
# Global exception handler
# ----------------------------
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"message": "Internal server error", "detail": str(exc)}
    )

# ----------------------------
# Run server
# ----------------------------
if __name__ == "__main__":
    print("🚀 Starting MindMate Backend Server...")
    print("📍 Server will be available at: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🔄 Press Ctrl+C to stop the server")
    print("-" * 50)

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
