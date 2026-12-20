"""Build output/museums.geojson from the Overpass results in input/.

Migrated from Main.xtend. Reads input/museum_<state>.txt for saxony,
thuringia and saxony-anhalt, resolves geometry for way/relation elements
via the local Overpass instances and missing addr:city tags via the local
Nominatim instances, then writes the merged FeatureCollection to
output/museums.geojson.

Usage: python main.py
"""
import json
from concurrent.futures import ThreadPoolExecutor

from geojson_writer import project_path, write_feature_collection
from nominatim_client import resolve_address
from overpass_client import parse_points_from_members, parse_points_from_nodes

STATES = ["saxony", "thuringia", "saxony-anhalt"]


def get_osm_extract():
    """Read and merge the per-state Overpass extracts from input/."""
    elements = []
    for state in STATES:
        with open(project_path("input", "museum_%s.txt" % state), encoding="utf-8") as f:
            elements.extend(json.load(f).get("elements") or [])
    return elements


def center(values):
    """Midpoint of the bounding box (min + (max - min) / 2), as in the Xtend original."""
    return min(values) + (max(values) - min(values)) / 2


def center_point(points):
    if not points:
        return None
    lons = [p[0] for p in points]
    lats = [p[1] for p in points]
    return (center(lons), center(lats))


def create_feature(element):
    tags = element.get("tags") or {}
    geometry = None
    if element.get("lon") is not None:
        geometry = (element["lon"], element["lat"])
    elif element.get("center") is not None:
        # ways/relations from an "out center;" query carry their center directly
        geometry = (element["center"]["lon"], element["center"]["lat"])
    elif element.get("type", "").lower() == "way" and element.get("nodes"):
        geometry = center_point(parse_points_from_nodes(element["nodes"]))
    elif element.get("type", "").lower() == "relation" and element.get("members"):
        geometry = center_point(parse_points_from_members(element["members"]))

    if geometry is None:
        return None

    properties = dict(tags)
    if tags.get("name") is not None:
        if properties.get("addr:city") is None:
            properties["addr:city"] = resolve_address(geometry[1], geometry[0])
        return {
            "type": "Feature",
            "id": str(element.get("id")),
            "geometry": {"type": "Point", "coordinates": [geometry[0], geometry[1]]},
            "properties": properties,
        }
    return None


def stats(elements):
    print(len(elements))
    print(len([e for e in elements if e.get("lon") is not None]))
    names = sorted({e["tags"]["name"] for e in elements
                    if (e.get("tags") or {}).get("name") is not None})
    print(len(names))
    for name in names:
        print(name)


def main():
    elements = get_osm_extract()
    stats(elements)
    with ThreadPoolExecutor(max_workers=8) as pool:
        features = [f for f in pool.map(create_feature, elements) if f is not None]
    write_feature_collection(
        {"type": "FeatureCollection", "features": features},
        project_path("output", "museums.geojson"))


if __name__ == "__main__":
    main()
