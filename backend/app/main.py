from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.database import engine, Base
from app.routers import sessions, plans, quizzes, errors, plants, analytics

Base.metadata.create_all(bind=engine)

app = FastAPI(title="NEET PG Study Tracker", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health")
def health():
    return {"status": "ok"}

app.include_router(sessions.router)
app.include_router(plans.router)
app.include_router(quizzes.router)
app.include_router(errors.router)
app.include_router(plants.router)
app.include_router(analytics.router)

# Serve frontend static files (must be last - catches all unmatched routes)
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
