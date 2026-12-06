from pydantic import ValidationError

from app.errors import AppError
from app.repositories.tickets import TicketRepository
from app.schemas.tickets import SortOrder, TicketCreate, TicketPatch
from app.services.ai.classifiers import AIClassifier, ClassificationResult


class TicketService:
    def __init__(self, repo: TicketRepository, classifier: AIClassifier):
        self.repo, self.classifier = repo, classifier

    def create(self, data: TicketCreate):
        return self.repo.create({**data.model_dump(), "status": "OPEN", "priority": "MEDIUM"})

    def list(self, status=None, priority=None, q=None, category=None, sort=SortOrder.NEWEST, page=None, page_size=None):
        paged = page is not None or page_size is not None
        size = page_size or 10
        return self.repo.list(status, priority, q.strip() if q else None, category, sort,
                              offset=((page or 1) - 1) * size if paged else None, limit=size if paged else None)

    def count(self, status=None, priority=None, q=None, category=None):
        return self.repo.count(status, priority, q.strip() if q else None, category)

    def get(self, id: int):
        ticket = self.repo.get(id)
        if ticket is None:
            raise AppError(404, "NOT_FOUND", "Ticket not found.")
        return ticket

    def update(self, id: int, patch: TicketPatch):
        current = self.get(id)
        data = patch.model_dump(exclude_unset=True, mode="json")
        if any(key in data and data[key] != getattr(current, key) for key in ("title", "description")):
            data.update(summary=None, classification_source=None, classified_at=None)
        ticket = self.repo.update(id, data)
        if ticket is None:
            raise AppError(404, "NOT_FOUND", "Ticket not found.")
        return ticket

    def delete(self, id: int):
        if not self.repo.delete(id):
            raise AppError(404, "NOT_FOUND", "Ticket not found.")

    def classify(self, id: int):
        snapshot = self.get(id)
        self.repo.release_read()
        try:
            output = self.classifier.classify(snapshot.title, snapshot.description)
            result = ClassificationResult.model_validate(output)
            if self.classifier.source not in ("MOCK", "GEMINI"):
                raise ValueError
        except AppError:
            raise
        except TimeoutError:
            raise AppError(504, "AI_TIMEOUT", "Classification timed out. Please retry.") from None
        except (ValidationError, ValueError, TypeError):
            raise AppError(502, "AI_INVALID", "AI returned an invalid classification.") from None
        except Exception:
            raise AppError(502, "AI_ERROR", "AI provider request failed.") from None
        return self.repo.apply_classification(snapshot, result.model_dump(mode="json"), self.classifier.source)
