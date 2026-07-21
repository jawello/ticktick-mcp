import json


async def test_get_focus_calls_correct_endpoint(mock_api):
    mock_api.return_value = [
        {"id": "f1", "type": 1, "startTime": "2026-07-14T09:00:00+0000", "endTime": "2026-07-14T10:00:00+0000", "duration": 3600}
    ]
    from ticktick_mcp.server import ticktick_get_focus, GetFocusInput
    result = json.loads(await ticktick_get_focus(
        GetFocusInput(from_date="2026-07-01", to_date="2026-07-14", focus_type=1)
    ))
    call = mock_api.await_args
    assert call.args[0] == "GET"
    assert call.args[1] == "focus"
    params = call.kwargs.get("params", {})
    assert params["from"].startswith("2026-07-01")
    assert params["to"].startswith("2026-07-14")
    assert params["type"] == 1
    assert result["count"] == 1
    assert result["focuses"][0]["duration"] == 3600


async def test_get_focus_rejects_invalid_type(mock_api):
    import pytest
    from ticktick_mcp.server import GetFocusInput
    with pytest.raises(Exception):
        GetFocusInput(from_date="2026-07-01", to_date="2026-07-14", focus_type=5)
