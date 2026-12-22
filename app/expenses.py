from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import Expense, User
from app.schemas import ExpenseCreate, ExpenseOut, ExpenseUpdate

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
    expense = get_owned_expense(expense_id, db, current_user)
    for field, value in data.model_dump(exclude_unset=True).items():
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
