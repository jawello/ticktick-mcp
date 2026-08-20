import json


async def test_get_focus_calls_correct_endpoint(mock_api):
    mock_api.return_value = [
        {"id": "f1", "type": 1, "startTime": "2026-07-14T09:00:00+0000", "endTime": "2026-07-14T10:00:00+0000", "duration": 3600}
    ]
    from ticktick_mcp.server import ticktick_get_focus
    result = json.loads(await ticktick_get_focus(from_date="2026-07-01", to_date="2026-07-14", focus_type=1))
    call = mock_api.await_args
    assert call.args[0] == "GET"
    assert call.args[1] == "focus"
    params = call.kwargs.get("params", {})
    assert params["from"].startswith("2026-07-01")
    assert params["to"].startswith("2026-07-14")
    assert params["type"] == 1
    assert result["count"] == 1
    assert result["focuses"][0]["duration"] == 3600


async def test_get_focus_rejects_invalid_type():
    """The 0/1 bound now lives in the tool schema, so validate through the tool."""
    import pytest
    from ticktick_mcp.server import mcp

    with pytest.raises(Exception, match="less than or equal to 1"):
        await mcp.call_tool(
            "ticktick_get_focus",
            {"from_date": "2026-07-01", "to_date": "2026-07-14", "focus_type": 5},
        )


async def test_get_focus_by_id(mock_api):
    mock_api.return_value = {"id":"f1","type":0,"duration":1500}
    from ticktick_mcp.server import ticktick_get_focus_by_id
    result = json.loads(await ticktick_get_focus_by_id(focus_id="f1", focus_type=0))
    call = mock_api.await_args
    assert call.args[0] == "GET"
    assert call.args[1] == "focus/f1"
    assert call.kwargs["params"]["type"] == 0
    assert result["focus"]["id"] == "f1"

async def test_delete_focus(mock_api):
    mock_api.return_value = {"id":"f1","type":0}
    from ticktick_mcp.server import ticktick_delete_focus
    result = json.loads(await ticktick_delete_focus(focus_id="f1", focus_type=0))
    call = mock_api.await_args
    assert call.args[0] == "DELETE"
    assert call.args[1] == "focus/f1"
    assert call.kwargs["params"]["type"] == 0
    assert result["success"] is True
