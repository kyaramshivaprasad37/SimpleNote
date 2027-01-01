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
    model_config = {"from_attributes" : True}
    id : UUID
    title : str
    body : str = ""
    tags : set[str] = Field(default_factory = set)
    todo_state : Literal["TODO", "DONE"] | None = None
    created_at : datetime

class NoteFilterParams(BaseModel):
    model_config = {"extra": "forbid"}

    todo_state : Literal["TODO", "DONE"] | None = None
    tag : str | None = None
    q : str | None = None
    limit : int = Field(default = 20, ge = 1, le = 100)
    offset : int = Field(default = 0, ge = 0)

class NoteUpdate(BaseModel):
    title : str = Field(default = None, min_length = 1, max_length = 120)
    body : str = None
    tags : set[str] = None
    todo_state : Literal["TODO", "DONE"] | None = None
