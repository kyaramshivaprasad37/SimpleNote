from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field
from typing import Literal

class NoteCreate(BaseModel):
    title : str = Field(min_length = 1, max_length = 120)
    body : str =  ""
    tags : set[str] = Field(default_factory = set)
    todo_state : Literal["TODO", "DONE"] | None = None

class NoteOut(BaseModel):
    id : UUID
    title : str
    body : str = ""
    tags : set[str] = Field(default_factory = set)
    todo_state : Literal["TODO", "DONE"] | None = None
    created_at : datetime
