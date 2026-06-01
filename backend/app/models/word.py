from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Word(Base):
    __tablename__ = "words"

    id: Mapped[int] = mapped_column(primary_key=True)
    term: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    definition: Mapped[str] = mapped_column(Text)
    example_sentence: Mapped[str] = mapped_column(Text, default="")
    category: Mapped[str] = mapped_column(String(100), default="general")  # e.g. "backend", "frontend", "devops"
    difficulty: Mapped[int] = mapped_column(default=1)  # 1=easy, 2=medium, 3=hard

    progress: Mapped[list["UserWordProgress"]] = relationship(back_populates="word")  # noqa: F821
