import json


async def test_filter_tasks_server_side_endpoint(mock_api):
    mock_api.return_value = [
        {"id": "t1", "projectId": "p1", "title": "Task", "status": 0, "priority": 5},
    ]
    from ticktick_mcp.server import ticktick_filter_tasks, FilterTasksInput

    result = json.loads(await ticktick_filter_tasks(
        FilterTasksInput(project_id="p1", priority=5, status="active")
    ))
    mock_api.assert_awaited_once()
    call = mock_api.await_args
    assert call.args[0] == "POST"
    assert call.args[1] == "task/filter"
    body = call.kwargs["json"]
    assert body["projectIds"] == ["p1"]
    assert body["priority"] == [5]
    assert body["status"] == [0]   # active = status code 0
    assert result["count"] == 1


async def test_filter_tasks_status_all_sends_both_codes(mock_api):
    mock_api.return_value = []
    from ticktick_mcp.server import ticktick_filter_tasks, FilterTasksInput

    await ticktick_filter_tasks(FilterTasksInput(project_id="p1", status="all"))
    body = mock_api.await_args.kwargs["json"]
    assert body["status"] == [0, 2]   # active + completed


async def test_filter_tasks_completed_only(mock_api):
    mock_api.return_value = [
        {"id": "c1", "projectId": "p1", "title": "Done", "status": 2,
         "completedTime": "2026-07-10T12:00:00.000+0000", "priority": 0},
    ]
    from ticktick_mcp.server import ticktick_filter_tasks, FilterTasksInput

    result = json.loads(await ticktick_filter_tasks(
        FilterTasksInput(project_id="p1", status="completed")
    ))
    body = mock_api.await_args.kwargs["json"]
    assert body["status"] == [2]
    assert result["count"] == 1
    assert result["tasks"][0]["status"] == "Completed"


async def test_filter_tasks_tag_filter(mock_api):
    mock_api.return_value = []
    from ticktick_mcp.server import ticktick_filter_tasks, FilterTasksInput

    await ticktick_filter_tasks(
        FilterTasksInput(project_id="p1", tag="urgent")
    )
    body = mock_api.await_args.kwargs["json"]
    assert body["tag"] == ["urgent"]


async def test_filter_tasks_no_project_sends_empty_projectids(mock_api):
    mock_api.return_value = []
    from ticktick_mcp.server import ticktick_filter_tasks, FilterTasksInput

    await ticktick_filter_tasks(FilterTasksInput())
    body = mock_api.await_args.kwargs["json"]
    assert "projectIds" not in body or body["projectIds"] is None


async def test_filter_tasks_rejects_due_before_after(mock_api):
    # due_before/due_after are removed from FilterTasksInput (breaking change)
    import pytest
    from ticktick_mcp.server import FilterTasksInput
    with pytest.raises(Exception):
        FilterTasksInput(project_id="p1", due_before="2026-07-14")
