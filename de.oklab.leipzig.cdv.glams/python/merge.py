"""Merge per-state GeoJSON files into output/museums.geojson.

Migrated from MergeMain.xtend. Reads output/museums_<state>.geojson for
sachsen-anhalt, sachsen and thueringen and writes the combined
FeatureCollection to output/museums.geojson.

Usage: python merge.py
"""
import json

from geojson_writer import project_path, write_feature_collection

STATES = ["sachsen-anhalt", "sachsen", "thueringen"]


def main():
    features = []
    for state in STATES:
        with open(project_path("output", "museums_%s.geojson" % state), encoding="utf-8") as f:
            features.extend(json.load(f).get("features") or [])
    write_feature_collection(
        {"type": "FeatureCollection", "features": features},
        project_path("output", "museums.geojson"))


if __name__ == "__main__":
    main()
