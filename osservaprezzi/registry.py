"""Stations registry module."""

from __future__ import annotations

from datetime import date
import logging
import re

from .exceptions import ApiError
from .models import GPSCoordinates, Registry, RegistryStation

_LOGGER = logging.getLogger(__name__)

_COLUMNS = 10
_HEADER_START = "idImpianto|"
_STATION_TYPES = {"Stradale", "Autostradale"}


def parse_registry(
    text: str, *, etag: str | None = None, last_modified: str | None = None
) -> Registry:
    """Create a registry from the CSV text; synchronous, it may take a while."""
    lines = text.removeprefix("\ufeff").split("\n")
    header = next(
        (i for i, line in enumerate(lines[:2]) if line.startswith(_HEADER_START)), None
    )
    if header is None:
        raise ApiError("Unexpected registry format")

    stations = []
    skipped = 0
    for line in lines[header + 1 :]:
        if not line.strip():
            continue
        station = _station_from_line(line)
        if station is None:
            skipped += 1
        else:
            stations.append(station)
    if skipped:
        _LOGGER.debug("Skipped %d invalid registry rows", skipped)

    return Registry(
        stations=stations,
        extraction_date=_extraction_date(lines[0]),
        etag=etag,
        last_modified=last_modified,
    )


def _extraction_date(line: str) -> date | None:
    """Read the extraction date, None if missing or invalid."""
    match = re.search(r"\d{4}-\d{2}-\d{2}", line)
    try:
        return date.fromisoformat(match.group()) if match else None
    except ValueError:
        return None


def _station_from_line(line: str) -> RegistryStation | None:
    """Create a station from a CSV row, None if the row is invalid."""
    fields = [" ".join(field.split()) for field in line.split("|")]
    if len(fields) < _COLUMNS:
        return None

    # Operator and name may contain the separator: the type column tells them apart
    type_index = 3
    if len(fields) > _COLUMNS:
        candidates = [
            i for i in range(3, len(fields) - 6) if fields[i] in _STATION_TYPES
        ]
        if len(candidates) != 1:
            return None
        type_index = candidates[0]

    try:
        station_id = int(fields[0])
    except ValueError:
        return None

    return RegistryStation(
        id=station_id,
        operator=" | ".join(filter(None, fields[1 : type_index - 1])),
        brand=fields[type_index - 1],
        type=fields[type_index],
        name=" | ".join(filter(None, fields[type_index + 1 : -5])),
        address=fields[-5],
        municipality=fields[-4],
        province=fields[-3],
        location=_location(fields[-2], fields[-1]),
    )


def _location(latitude: str, longitude: str) -> GPSCoordinates | None:
    """Create GPS coordinates, None if missing or invalid."""
    try:
        location = GPSCoordinates(float(latitude), float(longitude))
    except ValueError:
        return None
    if not (-90 <= location.latitude <= 90 and -180 <= location.longitude <= 180):
        return None
    return location if location.latitude or location.longitude else None
