"""API client unit tests."""

from __future__ import annotations

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker

from custom_components.gunkly.api import (
    GunklyApiError,
    GunklyAuthError,
    GunklyClient,
    GunklyConnectionError,
    GunklyRateLimitError,
    GunklyUnreachableError,
    normalize_url,
)

from .conftest import API, URL


@pytest.fixture
async def client(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> GunklyClient:
    """Client against the mocked URL."""
    return GunklyClient(async_get_clientsession(hass), URL + "/", "gk_x")


def test_normalize_url() -> None:
    """Scheme defaults to https and trailing slashes go away."""
    assert normalize_url("Gunkly.test/") == "https://gunkly.test"
    assert normalize_url("http://10.0.0.2:4865/") == "http://10.0.0.2:4865"
    with pytest.raises(ValueError):
        normalize_url("ftp://x")


async def test_error_mapping(client: GunklyClient, aioclient_mock: AiohttpClientMocker) -> None:
    """HTTP and transport failures map to the client's exceptions."""
    aioclient_mock.get(f"{API}/households/a/chores", status=401)
    with pytest.raises(GunklyAuthError):
        await client.get_chores("a")
    aioclient_mock.clear_requests()

    aioclient_mock.get(f"{API}/households/a/chores", status=429, headers={"Retry-After": "7"})
    with pytest.raises(GunklyRateLimitError) as rate:
        await client.get_chores("a")
    assert rate.value.retry_after == 7
    aioclient_mock.clear_requests()

    aioclient_mock.get(
        f"{API}/households/a/chores", status=404, json={"error": {"code": "not_found"}}
    )
    with pytest.raises(GunklyApiError) as api:
        await client.get_chores("a")
    assert (api.value.status, api.value.code) == (404, "not_found")
    aioclient_mock.clear_requests()

    aioclient_mock.get(f"{API}/households/a/chores", exc=TimeoutError)
    with pytest.raises(GunklyUnreachableError):
        await client.get_chores("a")
    aioclient_mock.clear_requests()

    aioclient_mock.get(f"{API}/households/a/chores", status=503)
    with pytest.raises(GunklyUnreachableError):
        await client.get_chores("a")
    aioclient_mock.clear_requests()

    aioclient_mock.get(f"{API}/households/a/chores", status=500)
    with pytest.raises(GunklyConnectionError) as server:
        await client.get_chores("a")
    assert not isinstance(server.value, GunklyUnreachableError)
    aioclient_mock.clear_requests()

    aioclient_mock.get(f"{API}/households/a/chores", text="<html>")
    with pytest.raises(GunklyConnectionError):
        await client.get_chores("a")


def test_parse_reminder_time() -> None:
    """reminderTime becomes a time; missing or malformed values are None."""
    from datetime import time

    from custom_components.gunkly.api import _parse_chore

    base = {"id": "c", "name": "n", "status": "today"}
    assert _parse_chore({**base, "reminderTime": "07:30"}).reminder_time == time(7, 30)
    assert _parse_chore(base).reminder_time is None
    assert _parse_chore({**base, "reminderTime": None}).reminder_time is None
    assert _parse_chore({**base, "reminderTime": "7h"}).reminder_time is None
