import json


async def test_get_all_habits(mock_api):
    mock_api.return_value = [{"id":"h1","name":"Read","status":0},{"id":"h2","name":"Run","status":0}]
    from ticktick_mcp.server import ticktick_get_all_habits
    result = json.loads(await ticktick_get_all_habits())
    call = mock_api.await_args
    assert call.args[0] == "GET"
    assert call.args[1] == "habit"
    assert result["count"] == 2

async def test_get_habit_by_id(mock_api):
    mock_api.return_value = {"id":"h1","name":"Read","goal":1.0,"repeatRule":"RRULE:FREQ=DAILY;INTERVAL=1","status":0}
    from ticktick_mcp.server import ticktick_get_habit, HabitIdInput
    result = json.loads(await ticktick_get_habit(HabitIdInput(habit_id="h1")))
    call = mock_api.await_args
    assert call.args[0] == "GET"
    assert call.args[1] == "habit/h1"
    assert result["habit"]["name"] == "Read"
