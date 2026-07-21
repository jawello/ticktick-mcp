import json
from tests.conftest import mock_api


async def test_get_completed_tasks_calls_correct_endpoint(mock_api):
    completed = [
        {"id": "t1", "projectId": "p1", "title": "Done thing",
         "status": 2, "completedTime": "2026-07-10T12:00:00.000+0000", "priority": 0},
    ]
    mock_api.return_value = completed

    from ticktick_mcp.server import ticktick_get_completed_tasks, CompletedTasksInput

    result = await ticktick_get_completed_tasks(
        CompletedTasksInput(project_id="p1")
    )
    data = json.loads(result)

    # Correct endpoint + method (the bug was calling GET project/{id}/data)
    mock_api.assert_awaited_once()
    call = mock_api.await_args
    assert call.args[0] == "POST"
    assert call.args[1] == "task/completed"
    # projectIds passed in the JSON body
    body = call.kwargs.get("json", {})
    assert body["projectIds"] == ["p1"]

    assert data["count"] == 1
    assert data["tasks"][0]["title"] == "Done thing"
    assert data["tasks"][0]["status"] == "Completed"


async def test_get_completed_tasks_with_date_range_passes_start_end(mock_api):
    mock_api.return_value = []

    from ticktick_mcp.server import ticktick_get_completed_tasks, CompletedTasksInput

    await ticktick_get_completed_tasks(
        CompletedTasksInput(
            project_id="p1",
            start_date="2026-07-01",
            end_date="2026-07-14",
        )
    )
    body = mock_api.await_args.kwargs["json"]
    assert body["startDate"].startswith("2026-07-01")
    assert body["endDate"].startswith("2026-07-14")
    assert body["projectIds"] == ["p1"]


async def test_get_completed_tasks_empty(mock_api):
    mock_api.return_value = []
    from ticktick_mcp.server import ticktick_get_completed_tasks, CompletedTasksInput
    result = json.loads(await ticktick_get_completed_tasks(
        CompletedTasksInput(project_id="p1")
    ))
    assert result["count"] == 0
