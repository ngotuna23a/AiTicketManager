from datetime import datetime, timezone

from sqlalchemy import case, delete, func, or_, select, update
from sqlalchemy.orm import Session

from app.errors import AppError
from app.models.entities import Category, Ticket
from app.schemas.tickets import SortOrder, TicketRead


def now():
    return datetime.now(timezone.utc)


class TicketRepository:
    def __init__(self, session: Session):
        self.session = session

    @staticmethod
    def dto(row: Ticket) -> TicketRead:
        return TicketRead(
            id=row.id, title=row.title, description=row.description,
            status=row.status, priority=row.priority,
            category=row.category.code if row.category else None,
            summary=row.summary, classification_source=row.classification_source,
            classified_at=row.classified_at, created_at=row.created_at, updated_at=row.updated_at,
        )

    def get(self, id: int) -> TicketRead | None:
        row = self.session.scalar(select(Ticket).where(Ticket.id == id).execution_options(populate_existing=True))
        return self.dto(row) if row else None

    @staticmethod
    def filters(status=None, priority=None, q=None, category=None):
        conditions = []
        if status is not None:
            conditions.append(Ticket.status == status)
        if priority is not None:
            conditions.append(Ticket.priority == priority)
        if category is not None:
            conditions.append(Ticket.category.has(Category.code == category))
        if q:
            conditions.append(or_(Ticket.title.contains(q, autoescape=True), Ticket.description.contains(q, autoescape=True)))
        return conditions

    def list(self, status=None, priority=None, q=None, category=None, sort=SortOrder.NEWEST, offset=None, limit=None) -> list[TicketRead]:
        orders = {
            SortOrder.NEWEST: (Ticket.created_at.desc(), Ticket.id.desc()),
            SortOrder.OLDEST: (Ticket.created_at.asc(), Ticket.id.asc()),
            SortOrder.UPDATED: (Ticket.updated_at.desc(), Ticket.id.desc()),
            SortOrder.PRIORITY: (case((Ticket.priority == "HIGH", 0), (Ticket.priority == "MEDIUM", 1), else_=2), Ticket.created_at.desc(), Ticket.id.desc()),
        }
        query = select(Ticket).where(*self.filters(status, priority, q, category)).order_by(*orders[sort])
        if limit is not None:
            query = query.limit(limit).offset(offset or 0)
        return [self.dto(row) for row in self.session.scalars(query)]

    def count(self, status=None, priority=None, q=None, category=None) -> int:
        return self.session.scalar(select(func.count(Ticket.id)).where(*self.filters(status, priority, q, category)))

    def create(self, data: dict) -> TicketRead:
        stamp = now()
        row = Ticket(**data, created_at=stamp, updated_at=stamp)
        try:
            self.session.add(row)
            self.session.commit()
            return self.get(row.id)
        except Exception:
            self.session.rollback()
            raise

    def mapped(self, data: dict) -> dict:
        values = dict(data)
        if "category" in values:
            code = values.pop("category")
            values["category_id"] = None if code is None else self.session.scalar(select(Category.id).where(Category.code == code))
            if code is not None and values["category_id"] is None:
                raise AppError(503, "UNAVAILABLE", "Category configuration unavailable.")
        return values

    def update(self, id: int, data: dict) -> TicketRead | None:
        try:
            values = self.mapped(data)
            self.session.execute(update(Ticket).where(Ticket.id == id).values(**values, updated_at=now()))
            self.session.commit()
            return self.get(id)
        except Exception:
            self.session.rollback()
            raise

    def delete(self, id: int) -> bool:
        try:
            result = self.session.execute(delete(Ticket).where(Ticket.id == id))
            self.session.commit()
            return result.rowcount == 1
        except Exception:
            self.session.rollback()
            raise

    def release_read(self):
        self.session.rollback()

    def apply_classification(self, snapshot: TicketRead, result: dict, source: str) -> TicketRead:
        try:
            values = self.mapped(result)
            stamp = now()
            changed = self.session.execute(
                update(Ticket).where(Ticket.id == snapshot.id, Ticket.updated_at == snapshot.updated_at)
                .values(**values, classification_source=source, classified_at=stamp, updated_at=stamp)
            )
            if changed.rowcount != 1:
                self.session.rollback()
                latest = self.get(snapshot.id)
                if latest is None:
                    raise AppError(404, "NOT_FOUND", "Ticket not found.")
                raise AppError(409, "CONFLICT", "Ticket changed while classifying. Reload and retry.")
            self.session.commit()
            return self.get(snapshot.id)
        except Exception:
            self.session.rollback()
            raise

    def counts(self) -> tuple[dict, dict]:
        statuses = dict(self.session.execute(select(Ticket.status, func.count()).group_by(Ticket.status)).all())
        priorities = dict(self.session.execute(select(Ticket.priority, func.count()).group_by(Ticket.priority)).all())
        return statuses, priorities
