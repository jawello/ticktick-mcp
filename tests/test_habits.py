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

async def test_create_habit(mock_api):
    mock_api.return_value = {"id":"h1","name":"Read","goal":1.0}
    from ticktick_mcp.server import ticktick_create_habit, CreateHabitInput
    result = json.loads(await ticktick_create_habit(
        CreateHabitInput(name="Read", repeat_rule="RRULE:FREQ=DAILY;INTERVAL=1")
    ))
    call = mock_api.await_args
    assert call.args[0] == "POST"
    assert call.args[1] == "habit"
    body = call.kwargs["json"]
    assert body["name"] == "Read"
    assert body["repeatRule"] == "RRULE:FREQ=DAILY;INTERVAL=1"
    assert result["habit"]["id"] == "h1"

async def test_update_habit(mock_api):
    mock_api.return_value = {"id":"h1","name":"Read more","goal":2.0}
    from ticktick_mcp.server import ticktick_update_habit, UpdateHabitInput
    result = json.loads(await ticktick_update_habit(
        UpdateHabitInput(habit_id="h1", name="Read more", goal=2.0)
    ))
    call = mock_api.await_args
    assert call.args[0] == "POST"
    assert call.args[1] == "habit/h1"
    body = call.kwargs["json"]
    assert body["name"] == "Read more"
    assert body["goal"] == 2.0
    assert result["habit"]["goal"] == 2.0
