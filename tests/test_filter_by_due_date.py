import json


async def test_filter_by_due_date_filters_active_tasks(mock_api):
    # _get_all_tasks_filtered calls GET project, then GET project/{id}/data.
    # For the test we patch _get_all_tasks_filtered directly.
    from unittest.mock import AsyncMock, patch
    with patch("ticktick_mcp.server._get_all_tasks_filtered", new_callable=AsyncMock) as g:
        g.return_value = [
            {"id": "t1", "title": "A", "dueDate": "2026-07-20T00:00:00+0000", "status": 0, "priority": 0, "projectId": "p1", "_project_name": "Proj"},
            {"id": "t2", "title": "B", "dueDate": "2026-07-10T00:00:00+0000", "status": 0, "priority": 0, "projectId": "p1", "_project_name": "Proj"},
        ]
        from ticktick_mcp.server import ticktick_filter_by_due_date, FilterByDueDateInput
        result = json.loads(await ticktick_filter_by_due_date(
            FilterByDueDateInput(due_before="2026-07-15")
        ))
    assert result["count"] == 1
    assert result["tasks"][0]["title"] == "B"


async def test_filter_by_due_date_after(mock_api):
    from unittest.mock import AsyncMock, patch
    with patch("ticktick_mcp.server._get_all_tasks_filtered", new_callable=AsyncMock) as g:
        g.return_value = [
            {"id": "t1", "title": "A", "dueDate": "2026-07-20T00:00:00+0000", "status": 0, "priority": 0, "projectId": "p1"},
            {"id": "t2", "title": "B", "dueDate": "2026-07-10T00:00:00+0000", "status": 0, "priority": 0, "projectId": "p1"},
        ]
        from ticktick_mcp.server import ticktick_filter_by_due_date, FilterByDueDateInput
        result = json.loads(await ticktick_filter_by_due_date(
            FilterByDueDateInput(due_after="2026-07-15")
        ))
    assert result["count"] == 1
    assert result["tasks"][0]["title"] == "A"


async def test_filter_by_due_date_range(mock_api):
    from unittest.mock import AsyncMock, patch
    with patch("ticktick_mcp.server._get_all_tasks_filtered", new_callable=AsyncMock) as g:
        g.return_value = [
            {"id": "t1", "title": "in", "dueDate": "2026-07-12T00:00:00+0000", "status": 0, "priority": 0, "projectId": "p1"},
            {"id": "t2", "title": "early", "dueDate": "2026-07-05T00:00:00+0000", "status": 0, "priority": 0, "projectId": "p1"},
            {"id": "t3", "title": "late", "dueDate": "2026-07-25T00:00:00+0000", "status": 0, "priority": 0, "projectId": "p1"},
        ]
        from ticktick_mcp.server import ticktick_filter_by_due_date, FilterByDueDateInput
        result = json.loads(await ticktick_filter_by_due_date(
            FilterByDueDateInput(due_after="2026-07-10", due_before="2026-07-20")
        ))
    assert result["count"] == 1
    assert result["tasks"][0]["title"] == "in"


async def test_filter_by_due_date_excludes_completed(mock_api):
    from unittest.mock import AsyncMock, patch
    with patch("ticktick_mcp.server._get_all_tasks_filtered", new_callable=AsyncMock) as g:
        g.return_value = [
            {"id": "t1", "title": "done", "dueDate": "2026-07-12T00:00:00+0000", "status": 2, "priority": 0, "projectId": "p1"},
        ]
        from ticktick_mcp.server import ticktick_filter_by_due_date, FilterByDueDateInput
        result = json.loads(await ticktick_filter_by_due_date(
            FilterByDueDateInput(due_after="2026-07-10", due_before="2026-07-20")
        ))
    assert result["count"] == 0
