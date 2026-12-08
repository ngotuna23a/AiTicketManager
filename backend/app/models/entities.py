from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Category(Base):
    __tablename__ = "categories"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(16), unique=True)
    name: Mapped[str] = mapped_column(String(40))


class Ticket(Base):
    __tablename__ = "tickets"
    __table_args__ = (
        CheckConstraint("length(trim(title)) BETWEEN 1 AND 120"),
        CheckConstraint("length(trim(description)) BETWEEN 1 AND 2000"),
        CheckConstraint("status IN ('OPEN','IN_PROGRESS','RESOLVED')"),
        CheckConstraint("priority IN ('LOW','MEDIUM','HIGH')"),
        CheckConstraint("summary IS NULL OR length(trim(summary)) BETWEEN 1 AND 300"),
        CheckConstraint("classification_source IS NULL OR classification_source IN ('MOCK','GEMINI')"),
        {"sqlite_autoincrement": True},
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(16), default="OPEN")
    priority: Mapped[str] = mapped_column(String(6), default="MEDIUM")
    category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"))
    category: Mapped[Category | None] = relationship(lazy="joined")
    summary: Mapped[str | None] = mapped_column(String(300))
    classification_source: Mapped[str | None] = mapped_column(String(6))
    classified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
