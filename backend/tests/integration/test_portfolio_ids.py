import pytest
from sqlalchemy import update

from app.models.entities import Ticket
from app.repositories.tickets import TicketRepository


@pytest.mark.parametrize('identifier', [9007199254740993, 9223372036854775807])
def test_signed_64_ids_survive_api_roundtrip(client, create, app, identifier):
    ticket = create()
    with app.state.engine.begin() as conn:
        conn.execute(update(Ticket).where(Ticket.id == ticket['id']).values(id=identifier))
    path = f'/tickets/{identifier}'
    response = client.get(path)
    assert response.status_code == 200
    assert response.json()['id'] == identifier
    assert f'"id":{identifier}' in response.text
    assert client.patch(path, json={'priority': 'HIGH'}).json()['id'] == identifier
    assert client.post(path + '/classify').json()['id'] == identifier
    assert client.delete(path).status_code == 204


def test_deleted_ids_not_reused_in_new_database(client, create):
    first = create()
    assert client.delete(f"/tickets/{first['id']}").status_code == 204
    second = create()
    assert second['id'] > first['id']
    assert client.get(f"/tickets/{first['id']}").status_code == 404


def test_delete_and_replace_during_ai_never_targets_replacement(client, create, app):
    first = create()
    replacement = []
    class ReplaceDuringAI:
        source = 'MOCK'

        def classify(self, *_):
            with app.state.sessions() as session:
                repo = TicketRepository(session)
                repo.delete(first['id'])
                replacement.append(repo.create({'title': 'Replacement', 'description': 'Synthetic', 'status': 'OPEN', 'priority': 'MEDIUM'}))
            return {'category': 'BILLING', 'priority': 'HIGH', 'summary': 'Old ticket result'}
    app.state.classifier = ReplaceDuringAI()
    assert client.post(f"/tickets/{first['id']}/classify").status_code == 404
    assert replacement[0].id != first['id']
    assert client.get(f'/tickets/{replacement[0].id}').json()['summary'] is None


def test_existing_schema_is_never_automatically_migrated(tmp_path):
    from sqlalchemy.schema import CreateTable
    from app.database import build_database, initialize
    from app.models.entities import Category
    engine, _ = build_database('sqlite:///' + str(tmp_path / 'legacy.db'))
    try:
        with engine.begin() as conn:
            conn.exec_driver_sql(str(CreateTable(Category.__table__).compile(engine)))
            conn.exec_driver_sql(str(CreateTable(Ticket.__table__).compile(engine)).replace('AUTOINCREMENT', ''))
        initialize(engine)
        with engine.connect() as conn:
            ddl = conn.exec_driver_sql("SELECT sql FROM sqlite_master WHERE name='tickets'").scalar_one()
            assert 'AUTOINCREMENT' not in ddl
    finally:
        engine.dispose()
