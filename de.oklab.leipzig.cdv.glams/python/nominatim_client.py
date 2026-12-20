"""Nominatim reverse geocoding (migrated from AdministrativeBoundaries.xtend).

Queries local Nominatim instances (docker containers mapped to ports
8081, 8082, 8083), falling back to the next port when one is not reachable.
"""
import json

from overpass_client import read_response

NOMINATIM_BASE = "http://localhost:808"
NOMINATIM_PORTS = (1, 2, 3)


def resolve_address(lat, lon, port_no=1):
    """Resolve coordinates to a city name via reverse geocoding."""
    if port_no > max(NOMINATIM_PORTS):
        return None
    url = ("%s%d/reverse.php?format=json&lat=%s&lon=%s&zoom=10"
           % (NOMINATIM_BASE, port_no, lat, lon))
    print(url)
    try:
        result = json.loads(read_response(url))
    except Exception:
        return resolve_address(lat, lon, port_no + 1)
    address = result.get("address") or {}
    city = address.get("city")
    return city if city else resolve_address(lat, lon, port_no + 1)
