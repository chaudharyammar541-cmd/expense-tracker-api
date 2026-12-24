from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import Expense, User
from app.schemas import ExpenseCreate, ExpenseOut, ExpenseUpdate, MonthlySummary

router = APIRouter(prefix="/expenses", tags=["expenses"])


@router.post("", response_model=ExpenseOut, status_code=status.HTTP_201_CREATED)
def create_expense(
    data: ExpenseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # The owner comes from the login token, never from the request body,
    # so nobody can add an expense to another user's account.
    expense = Expense(**data.model_dump(exclude_none=True), owner_id=current_user.id)
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


# Realistic years only: 0000-01 and 9999-12 used to crash month_range.
MONTH_PATTERN = r"^(19|20)\d{2}-(0[1-9]|1[0-2])$"


def month_range(month: str) -> tuple[date, date]:
    year, month_number = (int(part) for part in month.split("-"))
    start = date(year, month_number, 1)
    end = date(year + (month_number == 12), month_number % 12 + 1, 1)
    return start, end


@router.get("", response_model=list[ExpenseOut])
def list_my_expenses(
    category: str | None = Query(default=None, min_length=1, max_length=60),
    month: str | None = Query(default=None, pattern=MONTH_PATTERN),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Filter by owner first: a user only ever sees their own expenses.
    query = db.query(Expense).filter(Expense.owner_id == current_user.id)
    if category is not None:
        if not category.strip():
            raise HTTPException(
                status_code=422, detail="Category filter cannot be blank"
            )
        query = query.filter(func.lower(Expense.category) == category.strip().lower())
    if month is not None:
        start, end = month_range(month)
        query = query.filter(Expense.date >= start, Expense.date < end)
    return query.order_by(Expense.date.desc(), Expense.id.desc()).all()


@router.get("/summary", response_model=MonthlySummary)
def monthly_summary(
    month: str = Query(pattern=MONTH_PATTERN),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    start, end = month_range(month)
    rows = (
        db.query(
            Expense.category,
            func.sum(Expense.amount),
            func.count(Expense.id),
        )
        .filter(
            Expense.owner_id == current_user.id,
            Expense.date >= start,
            Expense.date < end,
        )
        .group_by(Expense.category)
        .order_by(func.sum(Expense.amount).desc())
        .all()
    )
    by_category = [
        {"category": category, "total": round(total, 2), "count": count}
        for category, total, count in rows
    ]
    return {
        "month": month,
        "total": round(sum(item["total"] for item in by_category), 2),
        "count": sum(item["count"] for item in by_category),
        "by_category": by_category,
    }


def get_owned_expense(expense_id: int, db: Session, current_user: User) -> Expense:
    # Another user's expense answers 404, same as a missing one,
    # so ids cannot be used to probe what other users saved.
    expense = (
        db.query(Expense)
        .filter(Expense.id == expense_id, Expense.owner_id == current_user.id)
        .first()
    )
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


@router.get("/{expense_id}", response_model=ExpenseOut)
def get_my_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_owned_expense(expense_id, db, current_user)


@router.patch("/{expense_id}", response_model=ExpenseOut)
def update_my_expense(
    expense_id: int,
    data: ExpenseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    changes = data.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(
            status_code=422, detail="Send at least one field to update"
        )
    # Only the note may be cleared with null; other fields are required,
    # so null there is a client error, not something to save or crash on.
    null_fields = [
        key for key, value in changes.items() if value is None and key != "note"
    ]
    if null_fields:
        raise HTTPException(
            status_code=422,
            detail=f"These fields cannot be empty: {', '.join(null_fields)}",
        )
    expense = get_owned_expense(expense_id, db, current_user)
    for field, value in changes.items():
        setattr(expense, field, value)
    db.commit()
    db.refresh(expense)
    return expense


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_my_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    expense = get_owned_expense(expense_id, db, current_user)
    db.delete(expense)
    db.commit()
