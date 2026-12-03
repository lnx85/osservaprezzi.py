from __future__ import annotations

from http import HTTPStatus
from typing import TYPE_CHECKING, Any
from unittest.mock import MagicMock, patch

import pytest

from osservaprezzi.const import (
    DEFAULT_TIMEOUT,
    PATH_API_FUELS,
    PATH_API_ZONES,
    REQUEST_HEADERS,
    URL_API_ENDPOINT,
)
from osservaprezzi.exceptions import ApiError, ApiTimeoutError
from osservaprezzi.models import GPSCoordinates

if TYPE_CHECKING:
    from osservaprezzi.client import Osservaprezzi


@pytest.mark.usefixtures("client", "mock_client_get_response_timeout")
async def test_get_response_timeout(
    client: Osservaprezzi,
) -> None:
    with pytest.raises(ApiTimeoutError):
        await client.get_fuels()


@pytest.mark.usefixtures("client", "mock_client_get_response_error")
async def test_get_response_error(
    client: Osservaprezzi,
) -> None:
    with pytest.raises(ApiError):
        await client.get_fuels()


@pytest.mark.usefixtures("client", "mock_client_post_response_timeout")
async def test_post_response_timeout(
    client: Osservaprezzi,
) -> None:
    with pytest.raises(ApiTimeoutError):
        await client.get_stations(GPSCoordinates(45.542662, 10.225224), radius=5)


@pytest.mark.usefixtures("client", "mock_client_post_response_error")
async def test_post_response_error(
    client: Osservaprezzi,
) -> None:
    with pytest.raises(ApiError):
        await client.get_stations(GPSCoordinates(45.542662, 10.225224), radius=5)


def mock_response(status: HTTPStatus, json: dict[str, Any] | None = None) -> MagicMock:
    request = MagicMock()
    response = request.return_value.__aenter__.return_value
    response.status = status
    response.json.return_value = json
    request.return_value.__aexit__.return_value = False
    return request


async def test_get_response_ok(client: Osservaprezzi) -> None:
    request = mock_response(
        HTTPStatus.OK, {"results": [{"id": "1-x", "description": "Benzina"}]}
    )
    with patch("aiohttp.ClientSession.get", request):
        fuels = await client.get_fuels()

    assert [fuel.name for fuel in fuels] == ["Benzina"]
    request.assert_called_once_with(
        f"{URL_API_ENDPOINT}/{PATH_API_FUELS}",
        timeout=DEFAULT_TIMEOUT,
        headers=REQUEST_HEADERS,
    )


async def test_get_response_unexpected_status(client: Osservaprezzi) -> None:
    request = mock_response(HTTPStatus.INTERNAL_SERVER_ERROR)
    with patch("aiohttp.ClientSession.get", request), pytest.raises(ApiError):
        await client.get_fuels()


@pytest.mark.parametrize(
    ("fuel_type", "expected"),
    [(None, {}), ("1-x", {"fuelType": "1-x"})],
)
async def test_post_response_ok(
    client: Osservaprezzi,
    fuel_type: str | None,
    expected: dict[str, str],
) -> None:
    request = mock_response(
        HTTPStatus.OK, {"results": [{"id": 1, "name": "Service Area 1"}]}
    )
    location = GPSCoordinates(45.542662, 10.225224)
    with patch("aiohttp.ClientSession.post", request):
        stations = await client.get_stations(location, radius=5, fuel_type=fuel_type)

    assert [station.name for station in stations] == ["Service Area 1"]
    request.assert_called_once_with(
        f"{URL_API_ENDPOINT}/{PATH_API_ZONES}",
        json={"points": [location.to_json()], "radius": 5, **expected},
        timeout=DEFAULT_TIMEOUT,
        headers=REQUEST_HEADERS,
    )


async def test_post_response_unexpected_status(client: Osservaprezzi) -> None:
    request = mock_response(HTTPStatus.INTERNAL_SERVER_ERROR)
    with patch("aiohttp.ClientSession.post", request), pytest.raises(ApiError):
        await client.get_stations(GPSCoordinates(45.542662, 10.225224), radius=5)


async def test_get_station_not_found(client: Osservaprezzi) -> None:
    with patch("aiohttp.ClientSession.get", mock_response(HTTPStatus.OK, {})):
        assert await client.get_station(1) is None


async def test_get_station_null_fields(client: Osservaprezzi) -> None:
    response = mock_response(
        HTTPStatus.OK,
        {"id": None, "name": None, "fuels": None, "services": None},
    )
    with patch("aiohttp.ClientSession.get", response):
        assert await client.get_station(1) is None
