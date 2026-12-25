from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app import models  # noqa: F401  (registers tables before create_all)
from app.auth import router as auth_router
from app.database import Base, engine
from app.expenses import router as expenses_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Expense Tracker API",
    description="Track personal expenses with a secure REST API.",
    version="0.8.0",
)

app.include_router(auth_router)
app.include_router(expenses_router)


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    # FastAPI's default 422 body is hard to read, so return the field
    # and a plain message for each problem instead.
    errors = []
    for error in exc.errors():
        field = ".".join(
            str(part)
            for part in error["loc"]
            if part not in ("body", "query", "path")
        )
        message = error["msg"].removeprefix("Value error, ")
        errors.append({"field": field or "input", "message": message})
    return JSONResponse(
        status_code=422,
        content={"detail": "Please check your input", "errors": errors},
    )


@app.get("/")
def root():
    return {"message": "Expense Tracker API is running"}


@app.get("/health")
def health_check():
    # Hosting services use this to confirm the API is alive.
    return {"status": "ok"}
