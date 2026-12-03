from __future__ import annotations

from typing import TYPE_CHECKING

from attr import dataclass
import pytest

from osservaprezzi.models import GPSCoordinates

from .const import STATION_DETAILS, STATIONS

if TYPE_CHECKING:
    from syrupy.assertion import SnapshotAssertion

    from osservaprezzi.client import Osservaprezzi


@dataclass
class StationsTest:
    """Stations test class."""

    location: GPSCoordinates
    radius: int


@pytest.mark.usefixtures("client", "mock_client_post_response")
@pytest.mark.parametrize(
    ("test", "response"),
    [
        (
            StationsTest(location=GPSCoordinates(45.542662, 10.225224), radius=5),
            {
                "success": True,
                "center": {"lat": 1.745, "lng": 5.934},
                "results": STATIONS,
            },
        ),
        (
            StationsTest(location=GPSCoordinates(0.0, 0.0), radius=1),
            {
                "success": True,
                "center": {"lat": 0.0, "lng": 0.0},
                "results": [],
            },
        ),
    ],
)
async def test_stations(
    client: Osservaprezzi,
    snapshot: SnapshotAssertion,
    test: StationsTest,
) -> None:
    assert snapshot(name="stations") == await client.get_stations(
        test.location, radius=test.radius
    )


@pytest.mark.usefixtures("client", "mock_client_get_response")
@pytest.mark.parametrize(
    ("station_id", "response"),
    [
        (1, STATION_DETAILS),
    ],
)
async def test_single_station(
    client: Osservaprezzi,
    snapshot: SnapshotAssertion,
    station_id: int,
) -> None:
    assert snapshot(name=f"station_{station_id}") == await client.get_station(
        station_id
    )
