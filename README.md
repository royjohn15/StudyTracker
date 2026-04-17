# NEET PG Study Tracker with Gamification

A full-stack web application for NEET PG aspirants to track study time, quiz performance, and schedule adherence, with a gamified plant growth system.

## Tech Stack
- **Backend:** FastAPI (Python) + SQLAlchemy ORM + SQLite3
- **Frontend:** HTML, CSS, Vanilla JavaScript + Chart.js

## Quick Start

### 1. Set up the backend

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate   # Linux/Mac
# venv\Scripts\activate    # Windows

# Install dependencies
pip install -r requirements.txt

# (Optional) Seed the database with sample data
python seed.py

# Start the server
uvicorn app.main:app --reload --port 8000
```

### 2. Open the frontend

Open `frontend/index.html` in your browser, or access `http://localhost:8000` (the backend serves the frontend as static files).

## Features

### Core
- **Study Tracker** — Log sessions with subject, topic, type (active/passive), and focus rating
- **Schedule Planner** — Plan weekly study goals, compare planned vs actual hours
- **Quiz Tracker** — Log quiz scores, track accuracy trends with charts
- **Dashboard** — Overview cards, weekly charts, quiz trends, plant visualization
- **Gamified Plant** — A plant that grows/wilts based on weekly study performance

### Advanced
- **Error Journal** — Log weak areas and incorrect questions
- **Spaced Revision** — Auto-generated revision schedule (Day 1, 3, 7, 15)
- **Burnout Detection** — Alerts when quiz accuracy drops or study hours decline

## Plant Rules
- **Happy (grows):** Weekly study completion ≥ 70%
- **Neutral (stays):** 40–70% completion
- **Sad (shrinks):** < 40% completion
- Plant resets each week with a rotating plant type

## API Endpoints

| Route | Description |
|---|---|
| `GET /api/health` | Health check |
| `POST/GET /api/sessions/` | Study sessions CRUD |
| `POST/GET /api/plans/` | Schedule plans CRUD |
| `POST/GET /api/quizzes/` | Quiz scores CRUD |
| `POST/GET/PUT /api/errors/` | Error journal CRUD |
| `GET/PUT /api/errors/revisions` | Revision schedule |
| `GET /api/plants/current` | Current plant state |
| `GET /api/plants/history` | Plant history |
| `GET /api/analytics/dashboard` | Dashboard data |
| `GET /api/analytics/daily` | Daily summary |
| `GET /api/analytics/weekly` | Weekly summary |
| `GET /api/analytics/monthly` | Monthly summary |
