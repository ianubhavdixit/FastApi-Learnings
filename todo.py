import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

def run(sql, params=()):
    """Run one SQL command and return (rows, cursor)."""
    conn = sqlite3.connect("tasks.db")
    conn.row_factory = sqlite3.Row
    with conn:  # saves the changes
        cur = conn.execute(sql, params)
        rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows, cur

run("""CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    done INTEGER NOT NULL DEFAULT 0
)""")

class Task(BaseModel):  # what the client must send
    title: str
    done: bool = False

@app.post("/tasks", status_code=201)
def create_task(task: Task):
    _, cur = run("INSERT INTO tasks (title, done) VALUES (?, ?)",
                 (task.title, task.done))
    return {"id": cur.lastrowid, "title": task.title, "done": task.done}

@app.get("/tasks")
def list_tasks():
    rows, _ = run("SELECT * FROM tasks")
    return rows  # done shows as 0 (no) or 1 (yes)

@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: Task):
    _, cur = run("UPDATE tasks SET title = ?, done = ? WHERE id = ?",
                 (task.title, task.done, task_id))
    if cur.rowcount == 0:
        raise HTTPException(404, "Task not found")
    return {"id": task_id, "title": task.title, "done": task.done}

@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    _, cur = run("DELETE FROM tasks WHERE id = ?", (task_id,))
    if cur.rowcount == 0:
        raise HTTPException(404, "Task not found")
