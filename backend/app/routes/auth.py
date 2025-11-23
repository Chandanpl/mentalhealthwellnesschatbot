from fastapi import APIRouter, HTTPException, Request
from ..utils.config import auth, db

router = APIRouter()

@router.post("/register")
async def register_user(request: Request):
    data = await request.json()
    email = data.get("email")
    password = data.get("password")
    if not email or not password:
        raise HTTPException(status_code=400, detail="Email and password required")
    try:
        user = auth.create_user(email=email, password=password)
        db.collection("users").document(user.uid).set({"email": email})
        return {"uid": user.uid, "email": email}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/verify-token")
async def verify_token(request: Request):
    data = await request.json()
    id_token = data.get("idToken")
    if not id_token:
        raise HTTPException(status_code=400, detail="ID token required")
    try:
        decoded_token = auth.verify_id_token(id_token)
        uid = decoded_token["uid"]
        return {"uid": uid}
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

@router.post("/password-reset")
async def password_reset(request: Request):
    data = await request.json()
    email = data.get("email")
    if not email:
        raise HTTPException(status_code=400, detail="Email required")
    try:
        link = auth.generate_password_reset_link(email)
        # You can send this link via email to the user using an email service
        return {"reset_link": link}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))