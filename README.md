✨ Features at a Glance
🎯 Core Features

💬 AI Chat Therapy – Conversational AI companion

🌈 Mood Tracking – Interactive mood orb with theme-based UI

🧠 Emotion Analysis – Advanced detection from text & speech

🧘‍♂️ Meditation Sessions – Guided mindfulness exercises

📓 Journaling – Personal reflection & mood logging

🎙️ Speech Processing – Voice input for convenience

🛠️ Technical Features

⚡ Real-time Chat – WebSocket live conversations

🤖 Multi-Model AI – OpenAI GPT & Google Gemini support

🔐 Firebase Integration – Secure authentication & data storage

📱 Responsive Design – Mobile-first, modern UI

🎨 Theme System – Dynamic UI based on mood

📊 Analytics Dashboard – Mood trends & activity summaries

🏗️ Architecture
Frontend (React + TypeScript)

React 18 + TypeScript | Vite

Tailwind CSS & shadcn/ui (Radix UI)

React Router DOM, Framer Motion animations

Firebase Auth + React Context API

Backend (FastAPI + Python)

FastAPI + Firebase Admin SDK

OpenAI GPT-4 & Google Gemini integration

Firebase Firestore database

Speech-to-text + custom emotion analysis

🚀 Quick Start
Prerequisites

Node.js ≥ 18

Python ≥ 3.8

Firebase project (Auth + Firestore)

OpenAI / Google Gemini API keys (optional)

1️⃣ Clone Repository
git clone https://github.com/surajjannu1/mental-wellness-chatbot
cd mental-wellness-chatbot

2️⃣ Backend Setup
# Recommended
python start-backend.py

# Manual
cd backend
python -m venv venv
# Activate venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
cp env.example .env
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

3️⃣ Frontend Setup
# Recommended
# Windows: start-frontend.bat
# macOS/Linux: ./start-frontend.sh

# Manual
cd frontend
npm install
cp env.example .env
npm run dev

🔧 Configuration
Firebase

Enable Authentication & Firestore

Download service account key → backend/app/credentials/serviceAccountKey.json

Update frontend/src/lib/firebase.ts

API Keys

OpenAI & Gemini (for AI responses)

Environment Files

Copy & configure .env in backend & frontend

📚 API Overview
Authentication

POST /api/auth/register – Register user

POST /api/auth/verify-token – Token verification

POST /api/auth/password-reset – Reset password

Chat

POST /api/chat/send – AI chat

GET /api/chat/history/{session_id} – Chat history

Emotion Analysis

POST /api/emotion/analyze – Text emotion analysis

POST /api/emotion/mood-entry – Mood logging

Speech Processing

POST /api/speech/transcribe – Audio transcription

POST /api/speech/text-to-speech – TTS

AI Model

POST /api/ai/generate – AI response

GET /api/ai/models – List available models

🎉 Key Highlights

✅ Real AI Chat with OpenAI & Gemini

✅ Emotion analysis & mood tracking

✅ Speech-to-text & TTS

✅ Multi-model AI with fallback

✅ Persistent sessions & history

✅ Secure Firebase Auth

✅ Responsive modern UI

🔮 Roadmap

🌐 Real-time WebSocket chat

📱 Mobile App (React Native)

📊 Advanced analytics dashboard

👩‍⚕️ Therapist integration

🌎 Multi-language support

🗣️ Voice emotion analysis

🎵 Meditation audio library