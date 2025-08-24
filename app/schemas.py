from pydantic import BaseModel
from typing import Optional, List

class ContactBase(BaseModel):
    email: Optional[str] = None
    phoneNumber: Optional[str] = None

class ContactCreate(ContactBase):
    pass

class Contact(ContactBase):
    id: int
    linkedId: Optional[int] = None
    linkPrecedence: str
    createdAt: str
    updatedAt: str
    deletedAt: Optional[str] = None

    class Config:
        orm_mode = True

class ContactResponse(BaseModel):
    primaryContatctId: int
    emails: List[str]
    phoneNumbers: List[str]
    secondaryContactIds: List[int]

class IdentifyResponse(BaseModel):
    contact: ContactResponse
