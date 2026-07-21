import pytest
from unittest.mock import AsyncMock, patch


@pytest.fixture
def mock_api():
    """Patch _make_request; yield the AsyncMock so tests can assert calls."""
    with patch("ticktick_mcp.server._make_request", new_callable=AsyncMock) as m:
        yield m
