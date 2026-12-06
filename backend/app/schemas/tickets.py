from datetime import datetime, timezone
from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class Status(str, Enum):
    OPEN = "OPEN"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"


class Priority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class CategoryCode(str, Enum):
    TECHNICAL = "TECHNICAL"
    BILLING = "BILLING"
    ACCOUNT = "ACCOUNT"
    OTHER = "OTHER"


class SortOrder(str, Enum):
    NEWEST = "newest"
    OLDEST = "oldest"
    PRIORITY = "priority"
    UPDATED = "updated"


class TicketCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=120, strict=True)
    description: str = Field(min_length=1, max_length=2000, strict=True)

    @field_validator("title", "description", mode="before")
    @classmethod
    def trim(cls, value):
        if isinstance(value, str) and "\x00" in value:
            raise ValueError("NUL characters are not supported.")
        return value.strip() if isinstance(value, str) else value


class TicketPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str | None = Field(default=None, min_length=1, max_length=120, strict=True)
    description: str | None = Field(default=None, min_length=1, max_length=2000, strict=True)
    status: Status | None = None
    priority: Priority | None = None
    category: CategoryCode | None = None

    @model_validator(mode="before")
    @classmethod
    def valid_patch(cls, data):
        if isinstance(data, dict):
            if not data:
                raise ValueError("Supply at least one field.")
            if any(v is None and k != "category" for k, v in data.items()):
                raise ValueError("Only category can be null.")
        return data

    @field_validator("title", "description", mode="before")
    @classmethod
    def trim(cls, value):
        if isinstance(value, str) and "\x00" in value:
            raise ValueError("NUL characters are not supported.")
        return value.strip() if isinstance(value, str) else value


class TicketRead(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    id: int = Field(gt=0, le=9223372036854775807)
    title: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=1, max_length=2000)
    status: Status
    priority: Priority
    category: CategoryCode | None
    summary: str | None = Field(min_length=1, max_length=300)
    classification_source: Literal["MOCK", "GEMINI"] | None
    classified_at: datetime | None
    created_at: datetime
    updated_at: datetime

    @field_validator("classified_at", "created_at", "updated_at")
    @classmethod
    def utc(cls, value):
        if value is None:
            return None
        return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


class StatusCounts(BaseModel):
    model_config = ConfigDict(extra="forbid")
    OPEN: int = Field(ge=0)
    IN_PROGRESS: int = Field(ge=0)
    RESOLVED: int = Field(ge=0)


class PriorityCounts(BaseModel):
    model_config = ConfigDict(extra="forbid")
    LOW: int = Field(ge=0)
    MEDIUM: int = Field(ge=0)
    HIGH: int = Field(ge=0)


class Stats(BaseModel):
    model_config = ConfigDict(extra="forbid")
    total: int = Field(ge=0)
    by_status: StatusCounts
    by_priority: PriorityCounts
