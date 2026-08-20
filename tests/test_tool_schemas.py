"""Tool schemas must be flat.

Wrapping every tool's arguments in a single `params` object is the shape that
broke the Hermes agent in production: it sent `{"query": "CSC"}` instead of
`{"params": {"query": "CSC"}}`, FastMCP rejected the call on validation, and
three rejections in a row tripped the client's circuit breaker, which then
reported the (perfectly healthy) server as unreachable for 60 seconds.
"""

import pytest


@pytest.fixture
async def tools():
    from ticktick_mcp.server import mcp

    return {t.name: t.inputSchema for t in await mcp.list_tools()}


async def test_no_tool_takes_a_params_wrapper(tools):
    offenders = [name for name, schema in tools.items() if "params" in schema.get("properties", {})]
    assert offenders == [], f"tools still wrap arguments in `params`: {offenders}"


async def test_no_argument_hides_behind_a_nested_model(tools):
    """Lists of task dicts are legitimately structured; a bare object standing
    in for the whole argument set is not."""
    offenders = []
    for name, schema in tools.items():
        for arg, spec in schema.get("properties", {}).items():
            if "$ref" in spec or "allOf" in spec or spec.get("type") == "object":
                offenders.append(f"{name}.{arg}")
    assert offenders == [], f"arguments hidden behind a nested model: {offenders}"


async def test_search_accepts_the_call_shape_that_failed_in_production(mock_api):
    from ticktick_mcp.server import mcp

    mock_api.side_effect = [
        [{"id": "p1", "name": "Personal", "closed": False}],
        {"tasks": [{"id": "t1", "title": "Enable Gmail API", "content": "", "items": []}]},
    ]

    result = await mcp.call_tool("ticktick_search_tasks", {"query": "gmail"})

    text = str(result)
    assert "validation error" not in text
    assert "Enable Gmail API" in text


async def test_descriptions_and_constraints_survive_flattening(tools):
    """Descriptions are what let a model fill flat arguments correctly."""
    search = tools["ticktick_search_tasks"]
    assert search["properties"]["query"].get("description")
    assert search["required"] == ["query"]

    focus_type = tools["ticktick_get_focus"]["properties"]["focus_type"]
    assert focus_type["minimum"] == 0 and focus_type["maximum"] == 1


async def test_both_entry_points_serve_one_server():
    """`python server.py` (Docker, Claude Code) and `python -m ticktick_mcp.server`
    (Hermes) were separate copies that had already drifted apart."""
    import server as root_entry
    from ticktick_mcp.server import mcp as package_mcp

    assert root_entry.mcp is package_mcp
