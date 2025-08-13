from __future__ import annotations

from pathlib import Path
from typing import List

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.responses import FileResponse
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from . import crud, models
from .schemas import TaskCreate, TaskRead, TaskUpdate


app = FastAPI(title="Task Tracker", version="1.0.0")

# CORS (allow all origins for simplicity)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


# API routes
@app.get("/api/tasks", response_model=List[TaskRead])
def api_list_tasks(db: Session = Depends(get_db)):
    return crud.list_tasks(db)


@app.post("/api/tasks", response_model=TaskRead, status_code=201)
def api_create_task(task_in: TaskCreate, db: Session = Depends(get_db)):
    return crud.create_task(db, task_in)


@app.get("/api/tasks/{task_id}", response_model=TaskRead)
def api_get_task(task_id: int, db: Session = Depends(get_db)):
    task = crud.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.patch("/api/tasks/{task_id}", response_model=TaskRead)
def api_update_task(task_id: int, task_in: TaskUpdate, db: Session = Depends(get_db)):
    task = crud.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return crud.update_task(db, task, task_in)


@app.delete("/api/tasks/{task_id}", status_code=204)
def api_delete_task(task_id: int, db: Session = Depends(get_db)):
    task = crud.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    crud.delete_task(db, task)
    return None


@app.post("/api/tasks/{task_id}/toggle", response_model=TaskRead)
def api_toggle_task(task_id: int, db: Session = Depends(get_db)):
    task = crud.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return crud.toggle_task_completion(db, task)


# Serve frontend
FRONTEND_DIR = (Path(__file__).resolve().parents[1] / "frontend").resolve()

if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/")
def serve_index():
    index_path = FRONTEND_DIR / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return {"message": "Task Tracker backend is running. Frontend not found."}