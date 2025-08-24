from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from . import crud, models, schemas, services
from .database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/identify", response_model=schemas.IdentifyResponse)
def identify(contact: schemas.ContactCreate, db: Session = Depends(get_db)):
    try:
        return services.identify_contact(db, contact)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
