from fastapi import FastAPI

from app import models  # noqa: F401  (registers tables before create_all)
from app.auth import router as auth_router
from app.database import Base, engine
from app.expenses import router as expenses_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Expense Tracker API",
    description="Track personal expenses with a secure REST API.",
    version="0.4.0",
)

app.include_router(auth_router)
app.include_router(expenses_router)


@app.get("/")
def root():
    return {"message": "Expense Tracker API is running"}


@app.get("/health")
def health_check():
    # Hosting services use this to confirm the API is alive.
    return {"status": "ok"}
