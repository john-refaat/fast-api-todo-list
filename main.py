from fastapi import FastAPI, HTTPException
from typing import List, Optional
from enum import IntEnum
from pydantic import BaseModel, Field

api = FastAPI()

class Priority(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3


class TodoBase(BaseModel):
    title: str = Field(min_length=3, max_length=100, description="Title of the todo item")
    description: Optional[str] = Field(max_length=500, description="Description of the todo item")
    priority: Priority = Field(default=Priority.LOW, description="Priority level of the todo item")


class TodoCreate(TodoBase):
    pass


class TodoUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    priority: Optional[Priority] = Field(default=None)


class Todo(TodoBase):
    id: int = Field(..., description="Unique Identifier of the Todo")


todo_list = [
    Todo(id=1, title="Sport", description="Go do the gym", priority=Priority.MEDIUM),
    Todo(id=2, title="Shopping", description="Buy groceries", priority=Priority.HIGH),
    Todo(id=3, title="Reading", description="Read a book for 30 minutes", priority=Priority.LOW),
    Todo(id=4, title="Work", description="Complete project report", priority=Priority.HIGH),
    Todo(id=5, title="Learning", description="Study Python for 1 hour", priority=Priority.MEDIUM)
]
todo_index = {todo.id: todo for todo in todo_list}


@api.get("/")
def index():
    return {"message": "Welcome to the FastAPI application!"}


@api.get("/todo/{todo_id}", response_model=Todo)
def get_todo(todo_id: int):
    if todo_id not in todo_index:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo_index.get(todo_id)


@api.get("/todo", response_model=list[Todo])
def get_todos(first_n:int = None):
    if first_n is None:
        return todo_list
    return todo_list[:first_n]


@api.post("/todo", response_model=Todo)
def add_todo(todo: TodoCreate):
    new_id = max(todo_index.keys()) + 1
    todo_list.append(Todo(
        id=new_id,
        title=todo.title,
        description=todo.description,
        priority=todo.priority
    ))
    todo_index[new_id] = todo_list[-1]
    return todo_index[new_id]


@api.put("/todo/{todo_id}", response_model=Todo)
def update_todo(todo_id: int, updated: TodoUpdate):
    todo = todo_index.get(todo_id)
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    if updated.title is not None:
        todo.title = updated.title
    if updated.description is not None:
        todo.description = updated.description
    if updated.priority is not None:
        todo.priority = updated.priority
    return todo_index[todo_id]


@api.delete("/todo/{todo_id}", response_model=Todo)
def delete_todo(todo_id: int):
    if todo_id not in todo_index:
        raise HTTPException(status_code=404, detail="Todo not found")
    deleted_todo = todo_index.get(todo_id)
    todo_list.remove(todo_index[todo_id])
    del todo_index[todo_id]
    return deleted_todo
