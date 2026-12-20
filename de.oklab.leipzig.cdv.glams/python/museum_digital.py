"""Scrape museum-digital.de museum lists per federal state into CSV.

Migrated from MuseumDigitalMain.xtend. Writes
output/museum-digital_<state>.csv for each state.

Usage: python museum_digital.py   (requires beautifulsoup4, see requirements.txt)
"""
from bs4 import BeautifulSoup

from geojson_writer import project_path, write_file
from overpass_client import read_response

HEADER = ["Name", "Ort", "InstNr", "Homepage", "Sammlungen", "Objekte"]
INSTR_NR_STR = "instnr="
STATES = {"st": "saxony-anhalt", "sachsen": "sachsen", "thue": "thuringia"}


def write_csv(state_id, state_name):
    url = "https://www.museum-digital.de/%s/index.php?t=museum" % state_id
    soup = BeautifulSoup(read_response(url), "html.parser")
    rows = [HEADER]
    for tr in soup.select(".overviewtable tr")[1:]:
        cells = tr.find_all("td", recursive=False)
        if len(cells) < 5:
            continue
        link = cells[0].select_one("a[href]")
        if link is None:
            continue
        name = link.get_text(strip=True)
        href = link.get("href", "")
        idx = href.find(INSTR_NR_STR)
        inst_nr = href[idx + len(INSTR_NR_STR):] if idx >= 0 else ""
        city = cells[1].select_one("a")
        homepage = cells[2].select_one("a[href]")
        colls = cells[3].select_one("a")
        objs = cells[4].select_one("a")
        rows.append([
            name,
            city.get_text() if city else "",
            inst_nr,
            homepage.get("href", "") if homepage else "",
            colls.get_text() if colls else "",
            objs.get_text() if objs else "",
        ])
    write_file("\n".join(";".join(row) for row in rows),
               project_path("output", "museum-digital_%s.csv" % state_name))


def main():
    for state_id, state_name in STATES.items():
        write_csv(state_id, state_name)


if __name__ == "__main__":
    main()
