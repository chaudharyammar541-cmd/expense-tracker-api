from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import Expense, User
from app.schemas import ExpenseCreate, ExpenseOut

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


@router.get("", response_model=list[ExpenseOut])
def list_my_expenses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Filter by owner first: a user only ever sees their own expenses.
    return (
        db.query(Expense)
        .filter(Expense.owner_id == current_user.id)
        .order_by(Expense.date.desc(), Expense.id.desc())
        .all()
    )
