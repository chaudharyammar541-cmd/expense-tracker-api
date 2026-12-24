from datetime import date as date_type

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserCreate(BaseModel):
    # Unknown fields are rejected, so a typo fails loudly instead of
    # being silently ignored.
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(min_length=8)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class CleanText:
    @field_validator("title", "category", mode="before")
    @classmethod
    def strip_text(cls, value):
        # "   " is not a real title; trimming first lets min_length reject it.
        return value.strip() if isinstance(value, str) else value

    @field_validator("note", mode="before")
    @classmethod
    def strip_note(cls, value):
        # A blank note means no note, so store None instead of spaces.
        if isinstance(value, str):
            return value.strip() or None
        return value


class ExpenseCreate(CleanText, BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=120)
    # An expense must cost something; zero, negative and infinite
    # amounts are rejected.
    amount: float = Field(gt=0, allow_inf_nan=False)
    category: str = Field(min_length=1, max_length=60)
    date: date_type | None = None
    note: str | None = Field(default=None, max_length=300)


class ExpenseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    amount: float
    category: str
    date: date_type
    note: str | None
    owner_id: int


class ExpenseUpdate(CleanText, BaseModel):
    model_config = ConfigDict(extra="forbid")

    # Every field is optional: send only what changed.
    title: str | None = Field(default=None, min_length=1, max_length=120)
    amount: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    category: str | None = Field(default=None, min_length=1, max_length=60)
    date: date_type | None = None
    note: str | None = Field(default=None, max_length=300)


class CategoryTotal(BaseModel):
    category: str
    total: float
    count: int


class MonthlySummary(BaseModel):
    month: str
    total: float
    count: int
    by_category: list[CategoryTotal]
