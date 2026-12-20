"""Resolve museums without addr:city to the nearest city via Nominatim.

Migrated from AdministrativeBoundaries.xtend. Reads output/museums.geojson
and writes output/resolved_cities.csv with columns name;coords;nextcity.

Usage: python administrative_boundaries.py
"""
import json

from geojson_writer import project_path, write_file
from nominatim_client import resolve_address


def find_missing_cities(features):
    ids_to_name = {}
    ids_no_city = {}
    for feature in features:
        fid = feature.get("id")
        properties = feature.get("properties") or {}
        ids_to_name[fid] = properties.get("name")
        if properties.get("addr:city") is None:
            ids_no_city[fid] = feature.get("geometry") or {}
    no_city_next_city = {}
    for fid, geometry in ids_no_city.items():
        coordinates = geometry.get("coordinates") or [None, None]
        lon, lat = coordinates[0], coordinates[1]
        no_city_next_city[fid] = resolve_address(lat, lon)
    return no_city_next_city, ids_to_name, ids_no_city


def main():
    with open(project_path("output", "museums.geojson"), encoding="utf-8") as f:
        features = json.load(f).get("features") or []

    no_city_next_city, ids_to_name, ids_no_city = find_missing_cities(features)
    lines = [";".join(["name", "coords", "nextcity"])]
    for fid, next_city in no_city_next_city.items():
        coordinates = (ids_no_city[fid].get("coordinates") or [None, None])
        coords = "%s,%s" % (coordinates[1], coordinates[0])
        lines.append(";".join([str(ids_to_name.get(fid)), coords, str(next_city)]))
    write_file("\n".join(lines), project_path("output", "resolved_cities.csv"))


if __name__ == "__main__":
    main()
