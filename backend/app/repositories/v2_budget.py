from sqlalchemy import case, func, select

from app.models.v2_entities import AiOperation, BudgetAccount, LiveGrant


class BudgetRepository:
    def __init__(self, session):
        self.session = session

    def existing(self, user_id, key):
        return self.session.scalar(select(AiOperation).where(AiOperation.requested_by == user_id,
            AiOperation.idempotency_key == key).execution_options(populate_existing=True))

    def operation(self, id):
        return self.session.get(AiOperation,id,populate_existing=True)

    def grant(self, id):
        return self.session.get(LiveGrant,id,populate_existing=True)

    def account(self, id):
        return self.session.get(BudgetAccount,id,populate_existing=True)

    def first_account(self):
        return self.session.scalar(select(BudgetAccount))

    def grant_used(self, id):
        return self.session.scalar(select(func.coalesce(func.sum(case(
            (AiOperation.state == 'SETTLED', AiOperation.actual_micro_usd),
            (AiOperation.state == 'CANCELLED',0),else_=AiOperation.reserved_micro_usd)),0)).where(AiOperation.grant_id == id))

    def add(self, value):
        self.session.add(value)
