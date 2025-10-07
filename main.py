from fastapi import FastAPI, HTTPException
from typing import List
from models import Todo, TodoCreate
from database import get_db_connection

app = FastAPI(title="FastAPI Todo App", version="1.0.0")

@app.get("/")
def root():
    return {"message": "Welcome to the FastAPI Todo API"}

@app.get("/todos", response_model=List[Todo])
def get_todos():
    conn = get_db_connection()
    todos = conn.execute("SELECT * FROM todos").fetchall()
    conn.close()
    return [dict(row) for row in todos]

@app.post("/todos", response_model=Todo)
def create_todo(todo: TodoCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO todos (title, completed) VALUES (?, ?)", (todo.title, todo.completed))
    conn.commit()
    todo_id = cursor.lastrowid
    conn.close()
    return {"id": todo_id, "title": todo.title, "completed": todo.completed}

@app.put("/todos/{todo_id}", response_model=Todo)
def update_todo(todo_id: int, updated: TodoCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE todos SET title=?, completed=? WHERE id=?", (updated.title, updated.completed, todo_id))
    conn.commit()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Todo not found")
    conn.close()
    return {"id": todo_id, "title": updated.title, "completed": updated.completed}

@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM todos WHERE id=?", (todo_id,))
    conn.commit()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Todo not found")
    conn.close()
    return {"message": f"Todo {todo_id} deleted successfully"}
