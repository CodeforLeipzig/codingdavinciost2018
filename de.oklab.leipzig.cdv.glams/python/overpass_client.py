"""Overpass API access (migrated from the Overpass parts of Main.xtend).

Geometry for way/relation elements is resolved by querying local Overpass
instances (docker containers mapped to ports 81, 82, 83), falling back to
the next port when one is not reachable.
"""
import json
import os
import urllib.request
from concurrent.futures import ThreadPoolExecutor

# local docker overpass instances, tried in order
OVERPASS_PORTS = (1, 2, 3)

# public Overpass API, used to refresh the input files (see update_inputs.py);
# override with the OVERPASS_URL environment variable if the default endpoint
# is unreachable (e.g. https://overpass.kumi.systems/api/interpreter)
PUBLIC_OVERPASS_URL = os.environ.get(
    "OVERPASS_URL", "https://overpass-api.de/api/interpreter")

USER_AGENT = "cdv-glams-update/1.0"


def read_response(url):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request) as conn:
        return conn.read().decode("utf-8")


def post_response(url, data):
    request = urllib.request.Request(
        url, data=data.encode("utf-8"),
        headers={"Content-Type": "application/x-www-form-urlencoded",
                 "User-Agent": USER_AGENT})
    with urllib.request.urlopen(request) as conn:
        return conn.read().decode("utf-8")


def local_overpass_url(query, port_no):
    return ("http://localhost:8%d/api/interpreter?data="
            "[out:json][timeout:25];(%s);out;" % (port_no, query))


def parse(url, fn):
    """Fetch url, apply fn to the first OsmElement, return fn's result or None."""
    try:
        data = json.loads(read_response(url))
    except Exception:
        return None
    elements = data.get("elements") or []
    if elements:
        return fn(elements[0])
    return None


def parse_point(node_id, port_no=1):
    """Resolve a node id to a (lon, lat) tuple, trying the next port on failure."""
    if port_no > max(OVERPASS_PORTS):
        return None
    url = local_overpass_url("node(%d)" % node_id, port_no)

    def fn(element):
        if element.get("lon") is not None:
            return (element["lon"], element["lat"])
        return None

    point = parse(url, fn)
    return point if point is not None else parse_point(node_id, port_no + 1)


def parse_points_from_nodes(node_ids, max_workers=8):
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        points = list(pool.map(parse_point, node_ids))
    return [p for p in points if p is not None]


def parse_way(way_id):
    """Resolve a way id to a list of (lon, lat) points of its nodes."""
    url = local_overpass_url("way(%d)" % way_id, 1)

    def fn(element):
        nodes = element.get("nodes")
        if nodes:
            return parse_points_from_nodes(nodes)
        return None

    return parse(url, fn)


def parse_points_from_members(members):
    points = []
    for member in members:
        way_points = parse_way(member.get("ref"))
        if way_points:
            points.extend(way_points)
    return points
