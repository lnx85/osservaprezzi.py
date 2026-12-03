"""Helpers definition."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from .models import (
    Brand,
    Fuel,
    GPSCoordinates,
    Marker,
    OpeningHours,
    Service,
    Station,
)


def _datetime_from_json(json: dict[str, Any], key: str) -> datetime | None:
    """Create a datetime from a JSON field, None if missing or null."""
    value = json.get(key)
    return datetime.fromisoformat(value) if value else None


def _float_from_json(json: dict[str, Any], key: str) -> float | None:
    """Create a float from a JSON field, None if missing or null."""
    value = json.get(key)
    return float(value) if value not in (None, "") else None


def brand_from_json(json: dict[str, Any]) -> Brand:
    """Create a brand from JSON."""
    return Brand(
        id=json.get("bandieraId", ""),
        name=json.get("bandiera") or "",
        markers=[
            marker_from_json(marker) for marker in json.get("logoMarkerList") or []
        ],
    )


def fuel_from_json(json: dict[str, Any]) -> Fuel:
    """Create a fuel from JSON."""
    return Fuel(
        id=json.get("id", 0),
        price=json.get("price", 0),
        name=json.get("name") or json.get("description") or "",
        fuel_id=json.get("fuelId", 0),
        is_self=json.get("isSelf", False),
        insert_date=_datetime_from_json(json, "insertDate"),
        validity_date=_datetime_from_json(json, "validityDate"),
    )


def gps_coordinates_from_json(json: dict[str, Any]) -> GPSCoordinates:
    """Create a GPS Coordinates from JSON."""
    return GPSCoordinates(
        latitude=json.get("lat", 0),
        longitude=json.get("lng", 0),
    )


def marker_from_json(json: dict[str, Any]) -> Marker:
    """Create a marker from JSON."""
    return Marker(
        type=json.get("tipoFile") or "",
        extension=json.get("estensione") or "",
        content=json.get("content") or "",
    )


def opening_hours_from_json(json: dict[str, Any]) -> OpeningHours:
    """Create opening hours from JSON."""
    return OpeningHours(
        id=json.get("orariAperturaId") or 0,
        day=json.get("giornoSettimanaId") or 0,
        morning_open=json.get("oraAperturaMattina"),
        morning_close=json.get("oraChiusuraMattina"),
        afternoon_open=json.get("oraAperturaPomeriggio"),
        afternoon_close=json.get("oraChiusuraPomeriggio"),
        is_continuous=json.get("flagOrarioContinuato") or False,
        continuous_open=json.get("oraAperturaOrarioContinuato"),
        continuous_close=json.get("oraChiusuraOrarioContinuato"),
        is_24h=json.get("flagH24") or False,
        is_closed=json.get("flagChiusura") or False,
        is_unknown=json.get("flagNonComunicato") or False,
        is_served=json.get("flagServito") or False,
        is_self=json.get("flagSelf") or False,
    )


def service_from_json(json: dict[str, Any]) -> Service:
    """Create a service from JSON."""
    return Service(
        id=json.get("id", ""),
        description=json.get("description") or "",
    )


def station_from_json(json: dict[str, Any]) -> Station:
    """Create a station from JSON."""
    return Station(
        id=json.get("id", 0),
        name=json.get("name") or "",
        description=json.get("nomeImpianto") or "",
        fuels=[fuel_from_json(fuel) for fuel in json.get("fuels") or []],
        location=gps_coordinates_from_json(json["location"])
        if json.get("location")
        else None,
        insert_date=_datetime_from_json(json, "insertDate"),
        address=json.get("address"),
        brand=json.get("brand"),
        email=json.get("email"),
        website=json.get("website"),
        phone=json.get("phoneNumber"),
        company=json.get("company"),
        services=[service_from_json(service) for service in json.get("services") or []],
        distance=_float_from_json(json, "distance"),
        opening_hours=[
            opening_hours_from_json(hours) for hours in json.get("orariapertura") or []
        ],
    )
