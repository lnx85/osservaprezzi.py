from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from osservaprezzi.helpers import (
    brand_from_json,
    fuel_from_json,
    gps_coordinates_from_json,
    marker_from_json,
    service_from_json,
    station_from_json,
)

from .const import STATION_DETAILS, STATIONS

if TYPE_CHECKING:
    from syrupy.assertion import SnapshotAssertion


@pytest.mark.parametrize(
    "json",
    [
        {"bandieraId": 1, "bandiera": "Brand #1"},
        {
            "bandieraId": 2,
            "bandiera": "Brand #2",
            "logoMarkerList": [
                {
                    "tipoFile": "logo",
                    "estensione": "png",
                    "content": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==",
                }
            ],
        },
    ],
)
async def test_brand_from_json(
    snapshot: SnapshotAssertion,
    json: dict[str, Any],
) -> None:
    assert snapshot(name="brand_from_json") == brand_from_json(json)


@pytest.mark.parametrize(
    "json",
    [
        {"id": "1-x", "description": "Benzina"},
        {
            "id": 75557219,
            "price": 2.079,
            "name": "Benzina",
            "fuelId": 1,
            "isSelf": False,
        },
        {
            "id": 75557219,
            "price": 2.079,
            "name": "Benzina",
            "fuelId": 1,
            "isSelf": False,
            "insertDate": "2024-07-02T12:00:38Z",
            "validityDate": "2024-07-02T11:59:00Z",
        },
    ],
)
async def test_fuel_from_json(
    snapshot: SnapshotAssertion,
    json: dict[str, Any],
) -> None:
    assert snapshot(name="fuel_from_json") == fuel_from_json(json)


@pytest.mark.parametrize(
    "json",
    [{"lat": 0, "lng": 0}, {"lat": 45.541553, "lng": 10.211802}],
)
async def test_gps_coordinates_from_json(
    snapshot: SnapshotAssertion,
    json: dict[str, Any],
) -> None:
    assert snapshot(name="gps_coordinates_from_json") == gps_coordinates_from_json(json)


@pytest.mark.parametrize(
    "json",
    [
        {
            "tipoFile": "logo",
            "estensione": "png",
            "content": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==",
        }
    ],
)
async def test_marker_from_json(
    snapshot: SnapshotAssertion,
    json: dict[str, Any],
) -> None:
    assert snapshot(name="marker_from_json") == marker_from_json(json)


@pytest.mark.parametrize(
    "json",
    [{"id": 1, "description": "Dummy Service"}, {"id": 6, "description": "Bancomat"}],
)
async def test_service_from_json(
    snapshot: SnapshotAssertion,
    json: dict[str, Any],
) -> None:
    assert snapshot(name="service_from_json") == service_from_json(json)


@pytest.mark.parametrize(
    "json",
    [*STATIONS, STATION_DETAILS],
)
async def test_station_from_json(
    snapshot: SnapshotAssertion,
    json: dict[str, Any],
) -> None:
    assert snapshot(name="station_from_json") == station_from_json(json)


def test_station_from_json_null_fields() -> None:
    station = station_from_json(
        {
            "id": 1,
            "name": None,
            "nomeImpianto": None,
            "fuels": None,
            "services": None,
            "insertDate": None,
            "location": None,
            "distance": None,
            "orariapertura": None,
        }
    )
    assert station.name == ""
    assert station.description == ""
    assert station.fuels == []
    assert station.services == []
    assert station.insert_date is None
    assert station.location is None
    assert station.distance is None
    assert station.opening_hours == []


def test_station_from_json_zero_distance() -> None:
    assert station_from_json({"id": 1, "distance": "0"}).distance == 0


def test_fuel_from_json_null_fields() -> None:
    fuel = fuel_from_json(
        {"id": 1, "name": None, "insertDate": None, "validityDate": None}
    )
    assert fuel.name == ""
    assert fuel.insert_date is None
    assert fuel.validity_date is None


def test_brand_from_json_null_fields() -> None:
    brand = brand_from_json({"bandieraId": 1, "bandiera": None, "logoMarkerList": None})
    assert brand.name == ""
    assert brand.markers == []
