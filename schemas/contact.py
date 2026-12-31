
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class ContactRequest(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    email: EmailStr

    subject: str = Field(min_length=2, max_length=255)
    message: str = Field(min_length=5, max_length=10000)

    phone: Optional[str] = Field(default=None, max_length=40)
    company: Optional[str] = Field(default=None, max_length=150)


class ContactResponse(BaseModel):
    success: bool
    message: str
    admin_notification_sent: bool
    confirmation_sent: bool
