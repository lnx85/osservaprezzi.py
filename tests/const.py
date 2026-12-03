from __future__ import annotations

from typing import Any

STATIONS: list[dict[str, Any]] = [
    {
        "id": 1,
        "name": "Service Area 1",
        "fuels": [
            {
                "id": 10001,
                "price": 2.079,
                "name": "Benzina",
                "fuelId": 1,
                "isSelf": False,
            },
            {
                "id": 10002,
                "price": 1.869,
                "name": "Benzina",
                "fuelId": 1,
                "isSelf": True,
            },
            {
                "id": 10003,
                "price": 1.989,
                "name": "Gasolio",
                "fuelId": 2,
                "isSelf": False,
            },
            {
                "id": 10004,
                "price": 1.779,
                "name": "Gasolio",
                "fuelId": 2,
                "isSelf": True,
            },
        ],
        "location": {
            "lat": 1.5,
            "lng": 5.9,
        },
        "insertDate": "1985-05-01T18:20:00+01:00",
        "address": "This is the service area address",
        "brand": "Octan",
        "distance": "1.2397111755203019",
    },
    {
        "id": 2,
        "name": "Service Area 2",
        "fuels": [
            {
                "id": 20001,
                "price": 1.839,
                "name": "Benzina",
                "fuelId": 1,
                "isSelf": True,
            },
            {
                "id": 20002,
                "price": 1.709,
                "name": "Gasolio",
                "fuelId": 2,
                "isSelf": True,
            },
        ],
        "location": {"lat": 1.6, "lng": 4.7},
        "insertDate": "1985-09-05T11:56:40+01:00",
        "brand": "Octan",
    },
]

STATION_DETAILS: dict[str, Any] = {
    "id": 1,
    "name": "Octan Service Area",
    "nomeImpianto": "Octan Service Area",
    "address": "Service Area Address",
    "brand": "Octan",
    "fuels": [
        {
            "id": 20001,
            "price": 1.839,
            "name": "Benzina",
            "fuelId": 1,
            "isSelf": True,
            "serviceAreaId": 1,
            "insertDate": "2024-07-02T12:00:38Z",
            "validityDate": "2024-07-02T11:59:00Z",
        },
        {
            "id": 20002,
            "price": 1.709,
            "name": "Gasolio",
            "fuelId": 2,
            "isSelf": True,
            "serviceAreaId": 1,
            "insertDate": "2024-07-02T12:00:38Z",
            "validityDate": "2024-07-02T11:59:00Z",
        },
    ],
    "phoneNumber": "",
    "email": "",
    "website": "",
    "company": "Ugo Legozzi",
    "services": [{"id": 6, "description": "Bancomat"}],
    "orariapertura": [
        {
            "orariAperturaId": 27708,
            "giornoSettimanaId": 1,
            "oraAperturaMattina": "06:45",
            "oraChiusuraMattina": "12:30",
            "oraAperturaPomeriggio": "14:00",
            "oraChiusuraPomeriggio": "19:00",
            "flagOrarioContinuato": False,
            "oraAperturaOrarioContinuato": None,
            "oraChiusuraOrarioContinuato": None,
            "flagH24": False,
            "flagChiusura": False,
            "flagNonComunicato": False,
            "flagServito": False,
            "flagSelf": True,
        },
    ],
}
