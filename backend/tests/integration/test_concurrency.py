from app.errors import AppError
from app.repositories.tickets import TicketRepository
from app.schemas.tickets import TicketPatch
from app.services.ai.classifiers import MockClassifier
from app.services.tickets import TicketService


def test_stale_update_guard(client,create,app):
    ticket=create();path=f"/tickets/{ticket['id']}"
    class ConcurrentEdit:
        source='MOCK'
        def classify(self,*args):
            with app.state.sessions() as s:
                TicketService(TicketRepository(s),MockClassifier()).update(ticket['id'],TicketPatch(description='Changed during AI'))
            return MockClassifier().classify(*args)
    app.state.classifier=ConcurrentEdit()
    assert client.post(path+'/classify').status_code==409
    latest=client.get(path).json()
    assert latest['description']=='Changed during AI' and latest['summary'] is None


def test_deleted_during_classification(client,create,app):
    ticket=create();path=f"/tickets/{ticket['id']}"
    class ConcurrentDelete:
        source='MOCK'
        def classify(self,*args):
            with app.state.sessions() as s:TicketRepository(s).delete(ticket['id'])
            return MockClassifier().classify(*args)
    app.state.classifier=ConcurrentDelete()
    assert client.post(path+'/classify').status_code==404
    assert client.get(path).status_code==404


def test_real_mode_missing_config_no_fallback(client,create,app):
    from app.config import Settings
    from app.services.ai.classifiers import GeminiClassifier
    app.state.classifier=GeminiClassifier(Settings(ai_mode='gemini',gemini_api_key='',gemini_model=''))
    ticket=create()
    assert client.get('/openapi.json').json()['x-ai-mode']=='GEMINI'
    assert client.post(f"/tickets/{ticket['id']}/classify").status_code==503
    assert client.get(f"/tickets/{ticket['id']}").json()['classification_source'] is None
