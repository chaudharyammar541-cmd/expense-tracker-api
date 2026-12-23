from datetime import date as date_type

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ExpenseCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    # An expense must cost something; zero or negative amounts are rejected.
    amount: float = Field(gt=0)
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


class ExpenseUpdate(BaseModel):
    # Every field is optional: send only what changed.
    title: str | None = Field(default=None, min_length=1, max_length=120)
    amount: float | None = Field(default=None, gt=0)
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
