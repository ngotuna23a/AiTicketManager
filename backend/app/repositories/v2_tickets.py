from sqlalchemy import case, delete, func, or_, select, update

from app.errors import AppError
from app.models.v2_entities import Category, Ticket
from app.repositories.v2_auth import now
from app.schemas.tickets import CategoryCode, Priority, SortOrder, Status
from app.schemas.v2 import TicketRead


class TicketRepository:
    def __init__(self, session):
        self.session = session

    @staticmethod
    def scope(actor):
        return [Ticket.owner_id == actor.user_id] if actor.role == 'CUSTOMER' else []

    @staticmethod
    def dto(row, category):
        return TicketRead(id=str(row.id), owner_id=str(row.owner_id), title=row.title, description=row.description,
            status=row.status, priority=row.priority, category=category, summary=row.summary,
            classification_source=row.classification_source, classified_at=row.classified_at,
            version=row.version, created_at=row.created_at, updated_at=row.updated_at)

    def query(self, actor):
        return select(Ticket, Category.code).outerjoin(Category, Category.id == Ticket.category_id).where(*self.scope(actor))

    def get(self, actor, id):
        row = self.session.execute(self.query(actor).where(Ticket.id == id).execution_options(populate_existing=True)).first()
        return self.dto(*row) if row else None

    def browse(self, actor, *, status=None, priority=None, search=None, category=None, sort=SortOrder.NEWEST, page=1, page_size=20):
        conditions = []
        if status is not None:
            conditions.append(Ticket.status == status)
        if priority is not None:
            conditions.append(Ticket.priority == priority)
        if category is not None:
            conditions.append(Category.code == category)
        if search and search.strip():
            conditions.append(or_(Ticket.title.contains(search.strip(), autoescape=True), Ticket.description.contains(search.strip(), autoescape=True)))
        order = {SortOrder.NEWEST:(Ticket.created_at.desc(),Ticket.id.desc()),
                 SortOrder.OLDEST:(Ticket.created_at.asc(),Ticket.id.asc()),
                 SortOrder.UPDATED:(Ticket.updated_at.desc(),Ticket.id.desc()),
                 SortOrder.PRIORITY:(case((Ticket.priority == 'HIGH',0),(Ticket.priority == 'MEDIUM',1),else_=2),Ticket.created_at.desc(),Ticket.id.desc())}[sort]
        query = self.query(actor).where(*conditions)
        total = self.session.scalar(select(func.count()).select_from(query.subquery()))
        items = [self.dto(*row) for row in self.session.execute(query.order_by(*order).limit(page_size).offset((page-1)*page_size))]
        return {'items':items,'total':total,'page':page,'page_size':page_size}

    def create(self, actor, data):
        stamp = now()
        row = Ticket(owner_id=actor.user_id, **data, status='OPEN',priority='MEDIUM',version=1,created_at=stamp,updated_at=stamp)
        self.session.add(row);self.session.flush()
        return self.get(actor,row.id)

    def mapped(self, data):
        values = dict(data)
        if 'category' in values:
            code = values.pop('category')
            values['category_id'] = self.session.scalar(select(Category.id).where(Category.code == code)) if code else None
            if code and values['category_id'] is None:
                raise AppError(503,'CATEGORY_UNAVAILABLE','Category configuration unavailable.')
        return values

    def update(self, actor, id, version, values):
        changed = self.session.execute(update(Ticket).where(Ticket.id == id, Ticket.version == version,
            Ticket.version < 9007199254740991, *self.scope(actor)).values(**self.mapped(values), version=Ticket.version+1, updated_at=now()))
        if changed.rowcount != 1:
            raise AppError(409,'VERSION_CONFLICT','Ticket changed. Reload before retrying.')
        return self.get(actor,id)

    def delete(self, actor, id, version):
        changed = self.session.execute(delete(Ticket).where(Ticket.id == id,Ticket.version == version,*self.scope(actor)))
        if changed.rowcount != 1:
            raise AppError(409,'VERSION_CONFLICT','Ticket changed. Reload before retrying.')

    def stats(self, actor):
        # One read transaction / one aggregate row, so counters share a snapshot.
        row = self.session.execute(select(func.count(Ticket.id),
            *[func.sum(case((Ticket.status == s.value,1),else_=0)) for s in Status],
            *[func.sum(case((Ticket.priority == p.value,1),else_=0)) for p in Priority],
            *[func.sum(case((Category.code == c.value,1),else_=0)) for c in CategoryCode])
            .select_from(Ticket).outerjoin(Category,Category.id == Ticket.category_id).where(*self.scope(actor))).one()
        total = row[0]
        statuses = dict(zip([s.value for s in Status],[int(v or 0) for v in row[1:4]]))
        priorities = dict(zip([p.value for p in Priority],[int(v or 0) for v in row[4:7]]))
        categories = dict(zip([c.value for c in CategoryCode],[int(v or 0) for v in row[7:11]]))
        return {'total':total,'open':statuses['OPEN'],'in_progress':statuses['IN_PROGRESS'],'resolved':statuses['RESOLVED'],
                'high_priority':priorities['HIGH'],'resolution_rate':round(100*statuses['RESOLVED']/total,2) if total else 0,
                'by_status':statuses,'by_priority':priorities,'by_category':categories}
