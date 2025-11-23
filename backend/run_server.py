#!/usr/bin/env python3
"""
Simple server runner for MindMate backend
"""

import sys
import os
from pathlib import Path

# Add the backend directory to Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

# Set development environment variables
os.environ.setdefault("DEBUG", "True")
os.environ.setdefault("SECRET_KEY", "dev-secret-key")
os.environ.setdefault("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:5173,http://127.0.0.1:3000,http://127.0.0.1:5173")

# Now import and run the app
if __name__ == "__main__":
    import uvicorn
    from app.main import app
    
    print("🚀 Starting MindMate Backend Server...")
    print("📍 Server will be available at: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🔄 Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=8000,  # Changed to 8001
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n👋 Server stopped. Goodbye!")
