from pydantic import ValidationError

from app.errors import AppError
from app.repositories.v2_auth import now, write_transaction
from app.schemas.v2 import identifier
from app.security.auth import denied
from app.services.ai.claude import ClaudeClassifier, ProviderReply
from app.services.ai.classifiers import ClassificationResult, MockClassifier
from app.services.v2.budget import request_hash


def conflict():
    return AppError(409,'VERSION_CONFLICT','Ticket changed. Reload before retrying.')


class TicketService:
    def __init__(self, repo, auth, budget, settings, key_loader, provider_factory=None):
        self.repo, self.auth, self.budget, self.settings = repo, auth, budget, settings
        self.key_loader, self.provider_factory = key_loader, provider_factory

    def _get(self, actor, id):
        try:
            numeric = identifier(id)
        except ValueError:
            raise AppError(422,'INVALID_IDENTIFIER','Invalid ticket identifier.') from None
        ticket = self.repo.get(actor,numeric)
        if ticket is None:
            raise AppError(404,'NOT_FOUND','Ticket not found.')
        return ticket

    def get(self, actor, id):
        return self._get(self.auth.recheck(actor),id)

    def list(self, actor, **query):
        actor = self.auth.recheck(actor)
        if actor.role == 'CUSTOMER' and query.get('assignment', 'all') != 'all':
            raise denied()
        return self.repo.browse(actor,**query)

    @staticmethod
    def require_manager(actor, ticket):
        if actor.role != 'ADMIN' and not (actor.role == 'STAFF' and ticket.assignee_id == str(actor.user_id)):
            raise denied()

    def assignees(self, actor):
        actor = self.auth.recheck(actor)
        if actor.role != 'ADMIN':
            raise denied()
        return self.repo.active_staff()

    def assign(self, actor, id, data):
        with write_transaction(self.repo.session):
            actor = self.auth.recheck(actor)
            current = self._get(actor, id)
            if actor.role not in ('STAFF', 'ADMIN'):
                raise denied()
            if current.version != data.expected_version:
                raise conflict()
            if actor.role == 'STAFF':
                if data.assignee_id != str(actor.user_id):
                    raise denied()
                if current.assignee_id is not None:
                    raise AppError(409, 'ALREADY_ASSIGNED', 'Ticket is already assigned. Reload the ticket.')
            target = identifier(data.assignee_id) if data.assignee_id is not None else None
            if target is not None and not self.repo.active_staff(target):
                raise AppError(422, 'INVALID_ASSIGNEE', 'Choose an active staff member.')
            result = self.repo.update(actor, identifier(id), data.expected_version, {'assignee_id':target})
        return result

    def messages(self, actor, id, after_id=None, limit=50):
        actor = self.auth.recheck(actor)
        ticket = self._get(actor, id)
        after = identifier(after_id) if after_id is not None else 0
        return self.repo.messages(identifier(ticket.id), after, limit)

    def send_message(self, actor, id, data):
        with write_transaction(self.repo.session):
            actor = self.auth.recheck(actor)
            current = self._get(actor, id)
            if actor.role != 'CUSTOMER':
                self.require_manager(actor, current)
            if current.version != data.expected_version:
                raise conflict()
            if current.status == 'RESOLVED':
                raise AppError(409, 'TICKET_RESOLVED', 'Resolved tickets do not accept messages.')
            updated = self.repo.update(actor, identifier(id), data.expected_version, {})
            message = self.repo.add_message(actor, identifier(id), data.body)
        return {'message':message, 'ticket':updated}

    def create(self, actor, data):
        with write_transaction(self.repo.session):
            actor = self.auth.recheck(actor)
            if actor.role != 'CUSTOMER':
                raise denied()
            result = self.repo.create(actor,data.model_dump())
        return result

    def update(self, actor, id, patch):
        with write_transaction(self.repo.session):
            actor = self.auth.recheck(actor)
            current = self._get(actor,id)
            self.require_manager(actor, current)
            values = patch.model_dump(exclude_unset=True,mode='json')
            version = values.pop('expected_version')
            if actor.role != 'ADMIN' and any(k in values for k in ('title','description')):
                raise denied()
            if current.version != version:
                raise conflict()
            if any(k in values and values[k] != getattr(current,k) for k in ('title','description')):
                values.update(summary=None,classification_source=None,classified_at=None)
            result = self.repo.update(actor,identifier(id),version,values)
        return result

    def delete(self, actor, id, version):
        with write_transaction(self.repo.session):
            actor = self.auth.recheck(actor)
            current = self._get(actor,id)
            if actor.role != 'ADMIN':
                raise denied()
            if current.version != version:
                raise conflict()
            self.repo.delete(actor,identifier(id),version)

    def stats(self, actor):
        actor = self.auth.recheck(actor)
        if actor.role not in ('STAFF','ADMIN'):
            raise denied()
        return self.repo.stats(actor)

    def _authorize_classify(self, actor, id, version):
        actor = self.auth.recheck(actor)
        current = self._get(actor,id)
        self.require_manager(actor, current)
        if current.version != version:
            raise conflict()
        return actor,current

    def classify(self, actor, id, version, key):
        actor = self.auth.recheck(actor)
        snapshot = self._get(actor,id)
        self.require_manager(actor, snapshot)
        source = self.settings.ai_mode.upper()
        fingerprint = request_hash(snapshot,version,source)
        if source != 'MOCK':
            replay = self.budget.replay(actor,key,fingerprint,snapshot)
            if replay is not None:
                return replay
        if snapshot.version != version:
            raise conflict()
        self.repo.session.rollback()  # No network during a SQLite read/write transaction.
        reservation = None
        if source != 'MOCK':
            reservation = self.budget.reserve(actor,key,fingerprint,snapshot,source)
            try:
                self.budget.dispatched(reservation,lambda:self._authorize_classify(actor,id,version))
            except AppError:
                self.budget.cancel_before_dispatch(reservation)
                raise
        try:
            if self.provider_factory:
                provider = self.provider_factory(source)
                reply = provider.request(snapshot.title,snapshot.description)
            elif source == 'MOCK':
                reply = ProviderReply(MockClassifier().classify(snapshot.title,snapshot.description))
            else:
                reply = ClaudeClassifier(self.settings,lambda:self.key_loader(source)).request(snapshot.title,snapshot.description)
        except Exception as error:
            if reservation:
                self.budget.unknown(reservation)
            if isinstance(error,AppError):
                raise
            if isinstance(error,TimeoutError):
                raise AppError(504,'AI_TIMEOUT','Classification timed out; no retry was sent.') from None
            raise AppError(502,'AI_ERROR','Classification failed; no fallback was sent.') from None
        if reservation and not self.budget.settle(reservation,reply.input_tokens,reply.output_tokens):
            raise AppError(502,'USAGE_UNVERIFIED','Provider usage exceeded approved bounds or could not be verified.')
        if reply.error:
            raise reply.error
        try:
            result = ClassificationResult.model_validate(reply.result).model_dump(mode='json')
        except (ValidationError,ValueError,TypeError):
            raise AppError(502,'AI_INVALID','AI returned an invalid classification.') from None
        with write_transaction(self.repo.session):
            actor,_ = self._authorize_classify(actor,id,version)
            updated = self.repo.update(actor,identifier(id),version,{**result,'classification_source':source,'classified_at':now()})
            if reservation:
                self.budget.repo.operation(reservation.id).persisted_ticket_version = updated.version
        return updated
