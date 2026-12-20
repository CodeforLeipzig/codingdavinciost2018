"""File writing helpers (migrated from GeoJSONWriter.xtend).

All paths are anchored at the project root (the parent of this python/
directory), so the scripts behave the same regardless of the current
working directory.
"""
import json
import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def project_path(*parts):
    return os.path.join(PROJECT_ROOT, *parts)


def write_feature_collection(feature_collection, file_name):
    write_file(json.dumps(feature_collection), file_name)


def write_file(content, file_name):
    parent = os.path.dirname(file_name)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(file_name, "w", encoding="utf-8") as f:
        f.write(content)
