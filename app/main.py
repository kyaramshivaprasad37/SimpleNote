from fastapi import FastAPI, status, Query, Body, HTTPException, Depends
from app.schemas.note import NoteCreate, NoteOut, NoteFilterParams, NoteUpdate
from uuid import UUID
from typing import Annotated
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.core.database import engine, get_db
from app.models import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="SimpleNote API")

@app.get("/health")
def health():
    return {"status":"ok"}

def find_note(note_id : UUID, db):
    note = db.get(models.Note, note_id)
    if note is None:
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, detail = "Note not found!")
    return note

@app.post("/notes", response_model=NoteOut, status_code=status.HTTP_201_CREATED)
def create_notes(*,
                 db:Session=Depends(get_db),
                 note_in : Annotated[NoteCreate,Body()]):

    note = models.Note(**note_in.model_dump(exclude={"tags"}), tags=list(note_in.tags))
    db.add(note)
    db.commit()
    db.refresh(note)
    return note

@app.get("/notes", response_model=list[NoteOut])
def get_notes(note_filter : Annotated[NoteFilterParams, Query()], db:Session = Depends(get_db)):
    stmt = select(models.Note)

    if note_filter.q is not None:
        stmt = stmt.where(
            models.Note.title.ilike(f"%{note_filter.q}%") | models.Note.body.ilike(f"%{note_filter.q}%")
        )

    if note_filter.tag is not None:
        stmt = stmt.where(models.Note.tags.any(note_filter.tag))

    if note_filter.todo_state is not None:
        stmt = stmt.where(models.Note.todo_state==note_filter.todo_state)

    return db.scalars(stmt.order_by(models.Note.created_at.desc()).offset(note_filter.offset).limit(note_filter.limit)).all()

@app.get("/notes/{note_id}", response_model = NoteOut)
def get_note(note_id : UUID, db:Session = Depends(get_db)):
    note = find_note(note_id, db)
    if note is not None:
        return note

@app.patch("/notes/{note_id}", response_model = NoteOut)
def patch_note(note_id : UUID,
               note_in : NoteUpdate,
               db:Session = Depends(get_db)):

    note = find_note(note_id, db)

    updated_note =  note_in.model_dump(exclude_unset=True)

    if "tags" in updated_note and updated_note["tags"] is not None:
        updated_note["tags"] = list(updated_note["tags"])

    for key, value in updated_note.items():
        setattr(note, key, value)

    db.commit()
    db.refresh(note)
    return note

@app.delete("/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(note_id : UUID,
                db:Session = Depends(get_db)):
    note = find_note(note_id, db)
    db.delete(note)
    db.commit()
