from datetime import datetime, timezone
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.errors import AppError
from app.schemas.tickets import TicketCreate, TicketPatch, TicketRead
from app.services.ai.classifiers import MockClassifier
from app.services.dashboard import DashboardService
from app.services.tickets import TicketService


class FakeRepo:
    def __init__(self):
        stamp=datetime.now(timezone.utc)
        self.record=TicketRead(id=1,title='Demo',description='Synthetic',status='OPEN',priority='MEDIUM',category='OTHER',summary='Old summary',classification_source='MOCK',classified_at=stamp,created_at=stamp,updated_at=stamp)
        self.writes=0;self.released=False

    def get(self,id): return self.record
    def release_read(self): self.released=True
    def create(self,data): self.writes+=1;return data
    def update(self,id,data): self.record=self.record.model_copy(update=data);self.writes+=1;return self.record
    def apply_classification(self,snapshot,result,source):
        assert self.released
        self.writes+=1
        return result,source


def test_service_create_defaults():
    repo=FakeRepo(); service=TicketService(repo,MockClassifier())
    result=service.create(TicketCreate(title=' Demo ',description=' Text '))
    assert result=={'title':'Demo','description':'Text','status':'OPEN','priority':'MEDIUM'}


def test_service_invalidation():
    repo=FakeRepo(); service=TicketService(repo,MockClassifier())
    original=repo.record
    unchanged=service.update(1,TicketPatch(title=' Demo '))
    assert unchanged.summary==original.summary
    changed=service.update(1,TicketPatch(description='Changed'))
    assert changed.summary is None and changed.classification_source is None and changed.classified_at is None
    assert changed.category==original.category and changed.priority==original.priority


def test_business_validation():
    for schema,data in [(TicketCreate,{'title':' ','description':'x'}),(TicketPatch,{}),(TicketPatch,{'status':None}),(TicketPatch,{'priority':'CRITICAL'})]:
        with pytest.raises(ValidationError): schema(**data)


def test_classify_service_success():
    repo=FakeRepo();service=TicketService(repo,MockClassifier())
    result,source=service.classify(1)
    assert source=='MOCK' and result['category']=='OTHER' and repo.writes==1


@pytest.mark.parametrize('output',[
    {'category':'INVALID','priority':'HIGH','summary':'ok'},
    {'category':'OTHER','priority':'BAD','summary':'ok'},
    {'category':'OTHER','priority':'LOW','summary':'x'*301},
    {'category':'OTHER','priority':'LOW','summary':' '},
    {'category':'OTHER','priority':'LOW','summary':'ok','status':'RESOLVED'},
])
def test_invalid_classification_no_write(output):
    repo=FakeRepo();before=repo.record
    service=TicketService(repo,SimpleNamespace(source='GEMINI',classify=lambda *args:output))
    with pytest.raises(AppError) as exc: service.classify(1)
    assert exc.value.status==502 and repo.writes==0 and repo.record==before


@pytest.mark.parametrize('failure,status',[(TimeoutError(),504),(RuntimeError('private'),502)])
def test_service_provider_failure(failure,status):
    repo=FakeRepo()
    def fail(*args):raise failure
    with pytest.raises(AppError) as exc:TicketService(repo,SimpleNamespace(source='GEMINI',classify=fail)).classify(1)
    assert exc.value.status==status and repo.writes==0 and 'private' not in exc.value.message


def test_mock_deterministic():
    classifier=MockClassifier()
    a=classifier.classify('Urgent login issue','Synthetic account blocked')
    assert a==classifier.classify('Urgent login issue','Synthetic account blocked')
    assert a['category']=='ACCOUNT' and a['priority']=='HIGH' and classifier.source=='MOCK'


def test_stats_zero_fill():
    result=DashboardService(SimpleNamespace(counts=lambda:({'OPEN':2},{'HIGH':2}))).stats()
    assert result.total==2 and result.by_status.RESOLVED==0 and result.by_priority.LOW==0
