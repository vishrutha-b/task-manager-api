import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock, MagicMock, patch

from app.main import app


# ── Health endpoints ──────────────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_root_health():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "Task Manager API"


@pytest.mark.asyncio
async def test_health_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert "timestamp" in response.json()


# ── Task model validation ─────────────────────────────────────────────────────
def test_task_status_values():
    from app.models import TaskStatus
    assert TaskStatus.todo == "todo"
    assert TaskStatus.in_progress == "in_progress"
    assert TaskStatus.done == "done"


def test_task_create_validation():
    from app.models import TaskCreate
    task = TaskCreate(title="Buy groceries", description="Milk, eggs", status="todo")
    assert task.title == "Buy groceries"
    assert task.status.value == "todo"


def test_task_create_title_required():
    from app.models import TaskCreate
    from pydantic import ValidationError
    with pytest.raises(ValidationError):
        TaskCreate(title="")  # min_length=1
