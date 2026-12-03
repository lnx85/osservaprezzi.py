"""Constants module."""

from __future__ import annotations

from aiohttp import ClientTimeout

DEFAULT_TIMEOUT = ClientTimeout(total=10)
REGISTRY_TIMEOUT = ClientTimeout(total=60)
URL_API_ENDPOINT = "https://carburanti.mise.gov.it/ospzApi"
PATH_API_BRANDS = "registry/alllogos"
PATH_API_FUELS = "registry/fuels"
PATH_API_ZONES = "search/zone"
PATH_API_SERVICE_AREA = "registry/servicearea/%d"
URL_REGISTRY = (
    "https://www.mimit.gov.it/images/exportCSV/anagrafica_impianti_attivi.csv"
)
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:128.0) Gecko/20100101 Firefox/128.0"
REQUEST_HEADERS = {
    "User-Agent": USER_AGENT,
    "Origin": "https://carburanti.mise.gov.it",
    "Host": "carburanti.mise.gov.it",
}
