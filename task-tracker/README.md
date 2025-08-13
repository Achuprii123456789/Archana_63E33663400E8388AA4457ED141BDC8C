# Task Tracker

A simple Task Tracker web app with a FastAPI backend and a lightweight frontend (Tailwind + JavaScript). Data is stored locally in SQLite.

## How to run

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Start the app:

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

3. Open the app in your browser:

- Local: `http://localhost:8000`

The API is available under `/api` (e.g., `GET /api/tasks`).

## Tests

Run automated tests:

```bash
pytest -q
```

## Features

- Create, list, edit, toggle complete, and delete tasks
- Priority (low, medium, high) and optional due date
- Local SQLite database
- Minimal, responsive UI