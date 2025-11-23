from pydantic import BaseModel, EmailStr
from typing import Optional

class User(BaseModel):
    id: Optional[int]
    name: str
    email: EmailStr
    hashed_password: Optional[str]
    google_id: Optional[str]
    created_at: Optional[str]
