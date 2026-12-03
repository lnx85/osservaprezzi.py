from __future__ import annotations

from datetime import date
from http import HTTPStatus
from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import pytest

from osservaprezzi.const import REGISTRY_TIMEOUT, URL_REGISTRY, USER_AGENT
from osservaprezzi.exceptions import ApiError, ApiTimeoutError
from osservaprezzi.models import GPSCoordinates, RegistryStation
from osservaprezzi.registry import parse_registry

if TYPE_CHECKING:
    from osservaprezzi.client import Osservaprezzi

HEADER = "idImpianto|Gestore|Bandiera|Tipo Impianto|Nome Impianto|Indirizzo|Comune|Provincia|Latitudine|Longitudine"  # codespell:ignore nome
ROW = "1|Rossi|Brand|Stradale|Name|Address|ROMA|RM|41.9|12.5"


def registry_text(*rows: str, title: str = "Estrazione del 2026-12-02") -> str:
    return "\n".join([title, HEADER, *rows, ""])


def mock_response(
    status: HTTPStatus, content: bytes = b"", headers: dict[str, str] | None = None
) -> MagicMock:
    request = MagicMock()
    response = request.return_value.__aenter__.return_value
    response.status = status
    response.read.return_value = content
    response.headers = headers or {}
    request.return_value.__aexit__.return_value = False
    return request


@pytest.mark.parametrize("prefix", ["", "\ufeff"])
@pytest.mark.parametrize("newline", ["\n", "\r\n"])
def test_parse_registry(prefix: str, newline: str) -> None:
    row = '63381|ENI "X" S.P.A.|Agip Eni|Stradale|19834\tMONTALLEGRO|SS.115  S.N.  |CITTÀ|AG|37.38895|13.351206'
    text = prefix + registry_text(row).replace("\n", newline)
    registry = parse_registry(text)

    assert registry.extraction_date == date(2026, 12, 2)
    assert registry.etag is None
    assert registry.last_modified is None
    assert registry.stations == [
        RegistryStation(
            id=63381,
            operator='ENI "X" S.P.A.',
            brand="Agip Eni",
            type="Stradale",
            name="19834 MONTALLEGRO",
            address="SS.115 S.N.",
            municipality="CITTÀ",
            province="AG",
            location=GPSCoordinates(37.38895, 13.351206),
        )
    ]


@pytest.mark.parametrize(
    ("operator", "name", "expected_operator", "expected_name"),
    [
        ("Rossi", "Name | site.it", "Rossi", "Name | site.it"),
        ("Rossi", "Name || site.it", "Rossi", "Name | site.it"),
        ("Rossi | site.it", "Name", "Rossi | site.it", "Name"),
        ("Rossi | site.it", "Name | site.it", "Rossi | site.it", "Name | site.it"),
    ],
)
def test_extra_separators(
    operator: str, name: str, expected_operator: str, expected_name: str
) -> None:
    row = f"1|{operator}|Brand|Autostradale|{name}|Address|ROMA|RM|41.9|12.5"
    (station,) = parse_registry(registry_text(row)).stations

    assert station.operator == expected_operator
    assert station.brand == "Brand"
    assert station.type == "Autostradale"
    assert station.name == expected_name
    assert station.address == "Address"


@pytest.mark.parametrize(
    "row",
    [
        "2|too|short",
        "x|Rossi|Brand|Stradale|Name|Address|ROMA|RM|41.9|12.5",
        "2|Rossi|Brand|Unknown|Name|site|Address|ROMA|RM|41.9|12.5",
        "2|Rossi|Brand|Stradale|Stradale|site|Address|ROMA|RM|41.9|12.5",
    ],
)
def test_invalid_row_is_skipped(row: str) -> None:
    registry = parse_registry(registry_text(row, ROW))
    assert [station.id for station in registry.stations] == [1]


@pytest.mark.parametrize(
    ("latitude", "longitude"),
    [
        ("", ""),
        ("x", "12.5"),
        ("nan", "12.5"),
        ("41.9", "inf"),
        ("91", "12.5"),
        ("41.9", "181"),
        ("0", "0"),
    ],
)
def test_invalid_location(latitude: str, longitude: str) -> None:
    row = f"1|Rossi|Brand|Stradale||Address|ROMA|RM|{latitude}|{longitude}"
    (station,) = parse_registry(registry_text(row)).stations
    assert station.location is None
    assert station.name == ""


@pytest.mark.parametrize("title", ["", "Estrazione", "Estrazione del 2026-99-99"])
def test_invalid_extraction_date(title: str) -> None:
    registry = parse_registry(registry_text(ROW, title=title))
    assert registry.extraction_date is None
    assert len(registry.stations) == 1


@pytest.mark.parametrize("text", ["", "<html></html>"])
def test_unexpected_format(text: str) -> None:
    with pytest.raises(ApiError):
        parse_registry(text)


async def test_get_registry(client: Osservaprezzi) -> None:
    request = mock_response(
        HTTPStatus.OK,
        registry_text(ROW).encode() + b"\xff",
        {"ETag": '"abc"', "Last-Modified": "Thu, 03 Dec 2026 07:51:06 GMT"},
    )
    with patch("aiohttp.ClientSession.get", request):
        registry = await client.get_registry()

    assert registry is not None
    assert [station.id for station in registry.stations] == [1]
    assert registry.etag == '"abc"'
    assert registry.last_modified == "Thu, 03 Dec 2026 07:51:06 GMT"
    request.assert_called_once_with(
        URL_REGISTRY, timeout=REGISTRY_TIMEOUT, headers={"User-Agent": USER_AGENT}
    )


async def test_get_registry_not_modified(client: Osservaprezzi) -> None:
    request = mock_response(HTTPStatus.NOT_MODIFIED)
    with patch("aiohttp.ClientSession.get", request):
        assert await client.get_registry(etag='"abc"', last_modified="date") is None

    request.assert_called_once_with(
        URL_REGISTRY,
        timeout=REGISTRY_TIMEOUT,
        headers={
            "User-Agent": USER_AGENT,
            "If-None-Match": '"abc"',
            "If-Modified-Since": "date",
        },
    )


@pytest.mark.parametrize(
    ("status", "content"),
    [(HTTPStatus.INTERNAL_SERVER_ERROR, b""), (HTTPStatus.OK, b"<html></html>")],
)
async def test_get_registry_bad_response(
    client: Osservaprezzi, status: HTTPStatus, content: bytes
) -> None:
    request = mock_response(status, content)
    with patch("aiohttp.ClientSession.get", request), pytest.raises(ApiError):
        await client.get_registry()


@pytest.mark.usefixtures("mock_client_get_response_timeout")
async def test_get_registry_timeout(client: Osservaprezzi) -> None:
    with pytest.raises(ApiTimeoutError):
        await client.get_registry()


@pytest.mark.usefixtures("mock_client_get_response_error")
async def test_get_registry_error(client: Osservaprezzi) -> None:
    with pytest.raises(ApiError):
        await client.get_registry()
