from fastapi import FastAPI, status, Query, Body, HTTPException
from app.schemas.note import NoteCreate, NoteOut, NoteFilterParams, NoteUpdate
from uuid import uuid4, UUID
from datetime import datetime, timezone
from typing import Annotated

app = FastAPI(title="SimpleNote API")

notes : list[dict] = []

@app.get("/health")
def health():
    return {"status":"ok"}

@app.post("/notes", response_model=NoteOut, status_code=status.HTTP_201_CREATED)
def create_notes(note_in : Annotated[NoteCreate, Body(
        openapi_examples = {
            "journal DONE" : {
                "summary" : "journal DONE",
                "description" : "this is normal journal TODO",
                "value" : {
                    "title" : "journal",
                    "body" : "this is journal",
                    "tags" : ["J", "life"],
                    "todo_state" : "DONE"
                }
            },
            "task TODO" : {
                "summary" : "task TODO",
                "description" : "this is normal task TODO",
                "value" : {
                    "title" : "task",
                    "body" : "this is task",
                    "tags" : ["J", "task"],
                    "todo_state" : "TODO"
                }
            },
            "invalid entry" : {
                "summary" : "invalid entry",
                "description" : "invalid entry",
                "value" : {
                    "title" : "something",
                    "body" : "",
                    "tags" : [],
                    "todo_state" : ""
                }
            }
        }
)]):
    temp_dict = {"id":uuid4(),
                "created_at" : datetime.now(timezone.utc),
                "internal_audit_log" : "created-via-api"}
    temp_dict.update(note_in.model_dump())
    notes.append(temp_dict)
    return temp_dict

@app.get("/notes", response_model = list[NoteOut])
def get_notes(note_filter : Annotated[NoteFilterParams, Query()]):
    result = notes

    new_list = []
    if note_filter.q is not None:
        for note in result:
            if  note_filter.q.lower() in note["title"].lower() or note_filter.q.lower() in note["body"].lower():
                new_list.append(note)
        result = new_list

    new_list = []
    if note_filter.tag is not None:
        for note in result:
            if note_filter.tag in note["tags"]:
                    new_list.append(note)
        result = new_list

    new_list = []
    if note_filter.todo_state is not None:
        for note in result:
            if note_filter.todo_state == note["todo_state"]:
                new_list.append(note)
        result = new_list

    return result[note_filter.offset : note_filter.offset + note_filter.limit]

def find_note(note_id : UUID):
    for note in notes:
        if note["id"] == note_id:
            return note

    raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, detail = "Note not found!")

@app.get("/notes/{note_id}", response_model = NoteOut)
def get_note(note_id : UUID):
    note = find_note(note_id)
    if note is not None:
        return note

@app.patch("/notes/{note_id}", response_model = NoteOut)
def patch_note(note_id : UUID,
               note_in : NoteUpdate):

    note = find_note(note_id)

    new_note =  note_in.model_dump(exclude_unset=True)
    note.update(new_note)
    return note

@app.delete("/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(note_id : UUID):
    note = find_note(note_id)
    notes.remove(note)
