"""
API REST de Gestão de Tarefas
Stack: FastAPI + SQLite + Pydantic
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import sqlite3, uvicorn

DB = "tasks.db"

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    db = get_db()
    db.execute("""CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        done BOOLEAN DEFAULT 0,
        priority TEXT DEFAULT 'medium'
    )""")
    db.commit()

app = FastAPI(title="Task Manager API", version="1.0.0")

class Task(BaseModel):
    title: str
    priority: Optional[str] = "medium"

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    done: Optional[bool] = None
    priority: Optional[str] = None

@app.on_event("startup")
def startup(): init_db()

@app.get("/tasks")
def list_tasks():
    db = get_db()
    return [dict(r) for r in db.execute("SELECT * FROM tasks").fetchall()]

@app.post("/tasks", status_code=201)
def create_task(task: Task):
    db = get_db()
    cur = db.execute("INSERT INTO tasks (title, priority) VALUES (?,?)", (task.title, task.priority))
    db.commit()
    return {"id": cur.lastrowid, **task.dict()}

@app.patch("/tasks/{task_id}")
def update_task(task_id: int, update: TaskUpdate):
    fields = {k: v for k, v in update.dict().items() if v is not None}
    if not fields:
        raise HTTPException(400, "No fields to update")
    sql = ", ".join(f"{k}=?" for k in fields)
    db = get_db()
    db.execute(f"UPDATE tasks SET {sql} WHERE id=?", (*fields.values(), task_id))
    db.commit()
    return {"updated": task_id}

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    db = get_db()
    db.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    db.commit()
    return {"deleted": task_id}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
