from sqlalchemy.orm import Session
from . import models, schemas, crud
from typing import Optional, List, Dict, Any

def identify_contact(db: Session, contact: schemas.ContactCreate) -> schemas.IdentifyResponse:
    email = contact.email
    phoneNumber = contact.phoneNumber

    # Case 1: No existing contact
    if not email and not phoneNumber:
        raise ValueError("Either email or phoneNumber must be provided")

    # Find existing contacts by email or phone
    contact_by_email = crud.get_contact_by_email(db, email) if email else None
    contact_by_phone = crud.get_contact_by_phone(db, phoneNumber) if phoneNumber else None

    # Case 2: No existing contact, create new primary
    if not contact_by_email and not contact_by_phone:
        new_contact = crud.create_contact(db, contact, "primary")
        return schemas.IdentifyResponse(
            contact=schemas.ContactResponse(
                primaryContatctId=new_contact.id,
                emails=[new_contact.email] if new_contact.email else [],
                phoneNumbers=[new_contact.phoneNumber] if new_contact.phoneNumber else [],
                secondaryContactIds=[]
            )
        )

    # Case 3: Only one existing contact, check if new info
    if contact_by_email and not contact_by_phone:
        if contact_by_email.phoneNumber == phoneNumber:
            # No new info, return existing
            return get_consolidated_contact(db, contact_by_email)
        else:
            # New info, create secondary
            new_contact = crud.create_contact(db, contact, "secondary", contact_by_email.id)
            return get_consolidated_contact(db, contact_by_email)

    if contact_by_phone and not contact_by_email:
        if contact_by_phone.email == email:
            # No new info, return existing
            return get_consolidated_contact(db, contact_by_phone)
        else:
            # New info, create secondary
            new_contact = crud.create_contact(db, contact, "secondary", contact_by_phone.id)
            return get_consolidated_contact(db, contact_by_phone)

    # Case 4: Both email and phone exist, but belong to different contacts
    if contact_by_email and contact_by_phone and contact_by_email.id != contact_by_phone.id:
        # Determine which is older (primary)
        if contact_by_email.createdAt < contact_by_phone.createdAt:
            primary = contact_by_email
            secondary = contact_by_phone
        else:
            primary = contact_by_phone
            secondary = contact_by_email
        # Update secondary to link to primary
        crud.update_contact_link(db, secondary.id, primary.id)
        # Create new secondary if new info
        if (email and email not in [c.email for c in crud.get_contacts_by_linked_id(db, primary.id) + [primary]]) or \
           (phoneNumber and phoneNumber not in [c.phoneNumber for c in crud.get_contacts_by_linked_id(db, primary.id) + [primary]]):
            crud.create_contact(db, contact, "secondary", primary.id)
        return get_consolidated_contact(db, primary)

    # Case 5: Both email and phone exist and belong to same contact
    if contact_by_email and contact_by_phone and contact_by_email.id == contact_by_phone.id:
        return get_consolidated_contact(db, contact_by_email)

    # Case 6: Only one exists, but new info
    if contact_by_email and not contact_by_phone:
        new_contact = crud.create_contact(db, contact, "secondary", contact_by_email.id)
        return get_consolidated_contact(db, contact_by_email)
    if contact_by_phone and not contact_by_email:
        new_contact = crud.create_contact(db, contact, "secondary", contact_by_phone.id)
        return get_consolidated_contact(db, contact_by_phone)

    # Fallback
    return get_consolidated_contact(db, contact_by_email or contact_by_phone)

def get_consolidated_contact(db: Session, primary_contact: models.Contact) -> schemas.IdentifyResponse:
    secondary_contacts = crud.get_contacts_by_linked_id(db, primary_contact.id)
    all_contacts = [primary_contact] + secondary_contacts
    emails = list(set([c.email for c in all_contacts if c.email]))
    phoneNumbers = list(set([c.phoneNumber for c in all_contacts if c.phoneNumber]))
    secondaryContactIds = [c.id for c in secondary_contacts]
    return schemas.IdentifyResponse(
        contact=schemas.ContactResponse(
            primaryContatctId=primary_contact.id,
            emails=emails,
            phoneNumbers=phoneNumbers,
            secondaryContactIds=secondaryContactIds
        )
    )
