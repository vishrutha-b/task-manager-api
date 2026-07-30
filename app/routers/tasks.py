from datetime import datetime
from typing import List, Optional

from bson import ObjectId
from fastapi import APIRouter, HTTPException, Query, status

from app.database import get_tasks_collection
from app.models import TaskCreate, TaskResponse, TaskStatus, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["Tasks"])


def _serialize(task: dict) -> dict:
    task["id"] = str(task["_id"])
    task.pop("_id", None)
    task["created_at"] = task["created_at"].isoformat()
    task["updated_at"] = task["updated_at"].isoformat()
    return task


# ── CREATE ────────────────────────────────────────────────────────────────────
@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(payload: TaskCreate):
    """Create a new task."""
    col = get_tasks_collection()
    now = datetime.utcnow()
    doc = {
        "title": payload.title,
        "description": payload.description,
        "status": payload.status,
        "created_at": now,
        "updated_at": now,
    }
    result = await col.insert_one(doc)
    created = await col.find_one({"_id": result.inserted_id})
    return TaskResponse(**_serialize(created))


# ── LIST ──────────────────────────────────────────────────────────────────────
@router.get("/", response_model=List[TaskResponse])
async def list_tasks(
    task_status: Optional[TaskStatus] = Query(None, alias="status"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
):
    """List all tasks with optional status filter and pagination."""
    col = get_tasks_collection()
    query = {}
    if task_status:
        query["status"] = task_status
    cursor = col.find(query).skip(skip).limit(limit).sort("created_at", -1)
    tasks = await cursor.to_list(length=limit)
    return [TaskResponse(**_serialize(t)) for t in tasks]


# ── GET ONE ───────────────────────────────────────────────────────────────────
@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: str):
    """Get a single task by ID."""
    col = get_tasks_collection()
    try:
        oid = ObjectId(task_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid task ID.")
    task = await col.find_one({"_id": oid})
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")
    return TaskResponse(**_serialize(task))


# ── UPDATE ────────────────────────────────────────────────────────────────────
@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(task_id: str, payload: TaskUpdate):
    """Update a task."""
    col = get_tasks_collection()
    try:
        oid = ObjectId(task_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid task ID.")
    update_data = payload.model_dump(exclude_none=True)
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update.")
    update_data["updated_at"] = datetime.utcnow()
    result = await col.update_one({"_id": oid}, {"$set": update_data})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Task not found.")
    updated = await col.find_one({"_id": oid})
    return TaskResponse(**_serialize(updated))


# ── DELETE ────────────────────────────────────────────────────────────────────
@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: str):
    """Delete a task."""
    col = get_tasks_collection()
    try:
        oid = ObjectId(task_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid task ID.")
    result = await col.delete_one({"_id": oid})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Task not found.")
