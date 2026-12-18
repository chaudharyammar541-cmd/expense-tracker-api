from fastapi import FastAPI

app = FastAPI(
    title="Expense Tracker API",
    description="Track personal expenses with a secure REST API.",
    version="0.1.0",
)


@app.get("/")
def root():
    return {"message": "Expense Tracker API is running"}


@app.get("/health")
def health_check():
    # Hosting services use this to confirm the API is alive.
    return {"status": "ok"}
