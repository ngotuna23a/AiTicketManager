import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app
from app.repositories.tickets import TicketRepository
from app.services.ai.classifiers import MockClassifier
from app.services.tickets import TicketService


@pytest.fixture
def app(tmp_path):
    return create_app(Settings(database_url=f"sqlite:///{tmp_path / 'test.db'}", ai_mode="mock"))


@pytest.fixture
def client(app):
    with TestClient(app, raise_server_exceptions=False) as client:
        yield client


@pytest.fixture
def service(app, client):
    with app.state.sessions() as session:
        yield TicketService(TicketRepository(session), MockClassifier())


@pytest.fixture
def create(client):
    def create(**overrides):
        response = client.post("/tickets", json={"title": "Demo invoice", "description": "Synthetic payment question", **overrides})
        assert response.status_code == 201, response.text
        return response.json()
    return create
