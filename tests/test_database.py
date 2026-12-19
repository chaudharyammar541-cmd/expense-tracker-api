from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import Expense, User


def make_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    return sessionmaker(bind=engine)()


def test_create_user_and_expense():
    db = make_session()
    user = User(email="ammar@example.com", hashed_password="hashed")
    db.add(user)
    db.commit()

    expense = Expense(title="Lunch", amount=500, category="Food", owner_id=user.id)
    db.add(expense)
    db.commit()

    saved = db.query(Expense).first()
    assert saved.title == "Lunch"
    assert saved.owner.email == "ammar@example.com"
    assert user.expenses[0].amount == 500
