from datetime import datetime
from uuid import UUID

from sqlalchemy import DateTime, String, func, text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base

class Note(Base):
    __tablename__ = "notes"

    id : Mapped[UUID] = mapped_column(primary_key=True, server_default=func.gen_random_uuid())
    title : Mapped[str] = mapped_column(String(120))
    body : Mapped[str] = mapped_column(server_default="")
    tags : Mapped[list[str]] = mapped_column(ARRAY(String), server_default=text("'{}'"))
    todo_state : Mapped[str | None]
    created_at : Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
