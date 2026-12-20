from fastapi import FastAPI, status
from app.schemas.note import NoteCreate, NoteOut
from uuid import uuid4
from datetime import datetime, timezone

app = FastAPI(title="SimpleNote API")

notes : list[dict] = []

@app.get("/health")
def health():
    return {"status":"ok"}

@app.post("/notes", response_model=NoteOut, status_code=status.HTTP_201_CREATED)
def create_notes(note_in : NoteCreate):
    temp_dict = {"id":uuid4(),
                "created_at" : datetime.now(timezone.utc),
                "internal_audit_log" : "created-via-api"}
    temp_dict.update(note_in.model_dump())
    notes.append(temp_dict)
    return temp_dict
