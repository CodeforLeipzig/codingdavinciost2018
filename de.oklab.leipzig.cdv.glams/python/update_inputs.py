"""Refresh the Overpass results in input/ from the public Overpass API.

Queries all museums (tourism=museum) in the federal states Saxony,
Thuringia and Saxony-Anhalt and stores the raw Overpass JSON as
input/museum_<state>.txt, replacing the previous extracts.

Usage: python update_inputs.py
"""
from geojson_writer import project_path, write_file
from overpass_client import PUBLIC_OVERPASS_URL, post_response

# state name -> ISO 3166-2 code of the federal state
STATES = {
    "saxony": "DE-SN",
    "thuringia": "DE-TH",
    "saxony-anhalt": "DE-ST",
}

QUERY_TEMPLATE = (
    "[out:json][timeout:180];"
    'area["ISO3166-2"="{iso}"]->.searchArea;'
    "("
    'node["tourism"="museum"](area.searchArea);'
    'way["tourism"="museum"](area.searchArea);'
    'relation["tourism"="museum"](area.searchArea);'
    ");"
    "out center;"
)


def update_state(state, iso):
    query = QUERY_TEMPLATE.format(iso=iso)
    print("querying %s (%s) ..." % (state, iso))
    content = post_response(PUBLIC_OVERPASS_URL, "data=" + query)
    write_file(content, project_path("input", "museum_%s.txt" % state))
    print("wrote input/museum_%s.txt" % state)


def main():
    for state, iso in STATES.items():
        update_state(state, iso)


if __name__ == "__main__":
    main()
