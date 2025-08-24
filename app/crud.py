from sqlalchemy.orm import Session
from . import models, schemas
from typing import Optional, List

def get_contact_by_email(db: Session, email: str) -> Optional[models.Contact]:
    return db.query(models.Contact).filter(models.Contact.email == email).first()

def get_contact_by_phone(db: Session, phoneNumber: str) -> Optional[models.Contact]:
    return db.query(models.Contact).filter(models.Contact.phoneNumber == phoneNumber).first()

def get_contacts_by_linked_id(db: Session, linkedId: int) -> List[models.Contact]:
    return db.query(models.Contact).filter(models.Contact.linkedId == linkedId).all()

def create_contact(db: Session, contact: schemas.ContactCreate, linkPrecedence: str, linkedId: Optional[int] = None) -> models.Contact:
    db_contact = models.Contact(
        email=contact.email,
        phoneNumber=contact.phoneNumber,
        linkedId=linkedId,
        linkPrecedence=linkPrecedence
    )
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)
    return db_contact

def update_contact_link(db: Session, contact_id: int, linkedId: int) -> models.Contact:
    db_contact = db.query(models.Contact).filter(models.Contact.id == contact_id).first()
    db_contact.linkedId = linkedId
    db_contact.linkPrecedence = "secondary"
    db.commit()
    db.refresh(db_contact)
    return db_contact
