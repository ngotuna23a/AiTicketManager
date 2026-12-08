from datetime import datetime, timezone
from enum import Enum
import re
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, SecretStr, field_validator, model_validator

from app.schemas.tickets import CategoryCode, Priority, Status, TicketCreate, TicketPatch

MAX_ID = 9223372036854775807
Version = Annotated[int, Field(strict=True, ge=1, le=9007199254740991)]


def identifier(value: str) -> int:
    if not isinstance(value, str) or not re.fullmatch(r'[1-9][0-9]{0,18}', value) or int(value) > MAX_ID:
        raise ValueError('Invalid canonical signed64 identifier.')
    return int(value)


def normalize_email(value: str) -> str:
    value = value.strip().lower()
    if not value.isascii() or value.count('@') != 1 or len(value) > 254:
        raise ValueError('Use an ASCII email address.')
    local, domain = value.split('@')
    if (not re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]{1,64}", local)
            or local.startswith('.') or local.endswith('.') or '..' in local or '.' not in domain
            or any(not re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', part) for part in domain.split('.'))):
        raise ValueError('Invalid email address.')
    return value


class Role(str, Enum):
    CUSTOMER = 'CUSTOMER'
    STAFF = 'STAFF'
    ADMIN = 'ADMIN'


class StrictModel(BaseModel):
    model_config = ConfigDict(extra='forbid')


class Login(StrictModel):
    email: str = Field(strict=True, min_length=3, max_length=254)
    password: SecretStr = Field(min_length=15, max_length=128)

    @field_validator('email')
    @classmethod
    def email_valid(cls, value):
        return normalize_email(value)


class Register(Login):
    display_name: str = Field(strict=True, min_length=1, max_length=80)

    @field_validator('display_name', mode='before')
    @classmethod
    def name_valid(cls, value):
        if isinstance(value, str):
            value = value.strip()
            if any(ord(c) < 32 for c in value):
                raise ValueError('Control characters are not allowed.')
        return value


class UserRead(StrictModel):
    id: str
    email: str
    display_name: str
    role: Role
    is_active: bool
    version: Version
    created_at: datetime
    updated_at: datetime


class Access(StrictModel):
    access_token: str
    token_type: Literal['bearer'] = 'bearer'
    expires_in: int
    user: UserRead


class AccountPage(StrictModel):
    items: list[UserRead]
    total: int
    page: int
    page_size: int


class AccountPatch(StrictModel):
    expected_version: Version
    role: Role | None = None
    is_active: bool | None = Field(default=None, strict=True)

    @model_validator(mode='after')
    def valid_changes(self):
        fields = self.model_fields_set - {'expected_version'}
        if not fields or any(getattr(self, key) is None for key in fields):
            raise ValueError('Supply a non-null role or active state.')
        return self


class V2TicketPatch(TicketPatch):
    expected_version: Version

    @model_validator(mode='after')
    def has_changes(self):
        if len(self.model_fields_set - {'expected_version'}) == 0:
            raise ValueError('Supply a changed field.')
        return self


class Classify(StrictModel):
    expected_version: Version


class Assignment(Classify):
    assignee_id: str | None

    @field_validator('assignee_id')
    @classmethod
    def valid_assignee(cls, value):
        if value is not None:
            identifier(value)
        return value


class MessageCreate(Classify):
    body: str = Field(strict=True, min_length=1, max_length=4000)

    @field_validator('body', mode='before')
    @classmethod
    def plain_text(cls, value):
        if isinstance(value, str):
            value = value.strip()
            if any(ord(c) < 32 and c not in '\n\r\t' for c in value):
                raise ValueError('Invalid control character.')
        return value


class StaffRead(StrictModel):
    id: str
    display_name: str


class MessageRead(StrictModel):
    id: str
    ticket_id: str
    sender: StaffRead
    body: str
    created_at: datetime


class MessagePage(StrictModel):
    items: list[MessageRead]
    next_cursor: str | None


class TicketRead(StrictModel):
    id: str
    owner_id: str
    assignee_id: str | None
    assignee_name: str | None
    title: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=1, max_length=2000)
    status: Status
    priority: Priority
    category: CategoryCode | None
    summary: str | None = Field(min_length=1, max_length=300)
    classification_source: Literal['MOCK', 'GEMINI', 'CLAUDE'] | None
    classified_at: datetime | None
    version: Version
    created_at: datetime
    updated_at: datetime

    @field_validator('id', 'owner_id')
    @classmethod
    def valid_id(cls, value):
        identifier(value)
        return value

    @field_validator('assignee_id')
    @classmethod
    def valid_assignee(cls, value):
        if value is not None:
            identifier(value)
        return value

    @field_validator('classified_at', 'created_at', 'updated_at')
    @classmethod
    def utc(cls, value):
        return value.replace(tzinfo=timezone.utc) if value is not None and value.tzinfo is None else value


class TicketPage(StrictModel):
    items: list[TicketRead]
    total: int = Field(ge=0)
    page: int = Field(ge=1)
    page_size: int = Field(ge=1, le=100)


class MessagePosted(StrictModel):
    message: MessageRead
    ticket: TicketRead


# Re-export the unchanged strict create DTO shared with the legacy contract.
__all__ = ['Access', 'Classify', 'Login', 'Register', 'Role', 'TicketCreate', 'TicketRead',
           'TicketPage', 'V2TicketPatch', 'UserRead', 'identifier', 'normalize_email']
