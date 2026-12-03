"""Models module."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date, datetime


@dataclass(frozen=True)
class GPSCoordinates:
    """GPS coordinates definition."""

    latitude: float
    longitude: float

    def to_json(self) -> dict[str, float]:
        """Return JSON representation of the object."""
        return {
            "lat": self.latitude,
            "lng": self.longitude,
        }


@dataclass(frozen=True)
class Fuel:
    """Fuel definition."""

    id: int
    price: float
    name: str
    fuel_id: int
    is_self: bool
    insert_date: datetime | None
    validity_date: datetime | None


@dataclass(frozen=True)
# pylint: disable-next=too-many-instance-attributes
class Station:
    """Station definition."""

    id: int
    name: str
    description: str
    fuels: list[Fuel]
    location: GPSCoordinates | None
    insert_date: datetime | None
    address: str | None
    brand: str | None
    email: str | None
    website: str | None
    phone: str | None
    company: str | None
    services: list[Service] | None
    distance: float | None = None
    opening_hours: list[OpeningHours] = field(default_factory=list)


@dataclass(frozen=True)
class Marker:
    """Marker definition."""

    type: str
    extension: str
    content: str


@dataclass(frozen=True)
class Brand:
    """Brand definition."""

    id: int
    name: str
    markers: list[Marker]


@dataclass(frozen=True)
class Service:
    """Service definition."""

    id: str | int
    description: str


@dataclass(frozen=True)
# pylint: disable-next=too-many-instance-attributes
class OpeningHours:
    """Opening hours definition."""

    id: int
    day: int
    morning_open: str | None
    morning_close: str | None
    afternoon_open: str | None
    afternoon_close: str | None
    is_continuous: bool
    continuous_open: str | None
    continuous_close: str | None
    is_24h: bool
    is_closed: bool
    is_unknown: bool
    is_served: bool
    is_self: bool


@dataclass(frozen=True)
# pylint: disable-next=too-many-instance-attributes
class RegistryStation:
    """Registry station definition."""

    id: int
    operator: str
    brand: str
    type: str
    name: str
    address: str
    municipality: str
    province: str
    location: GPSCoordinates | None


@dataclass(frozen=True)
class Registry:
    """Stations registry definition."""

    stations: list[RegistryStation]
    extraction_date: date | None
    etag: str | None = None
    last_modified: str | None = None
