from fastapi import FastAPI

from app import models  # noqa: F401  (registers tables before create_all)
from app.database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Expense Tracker API",
    description="Track personal expenses with a secure REST API.",
    version="0.2.0",
)


@app.get("/")
def root():
    return {"message": "Expense Tracker API is running"}


@app.get("/health")
def health_check():
    # Hosting services use this to confirm the API is alive.
    return {"status": "ok"}
