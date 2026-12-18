import gazpacho
import json

URL = "https://en.wikipedia.org/wiki/List_of_world_records_in_swimming"
RECORDS = (0, 1, 3, 4)
COURSES = ("LC Men", "LC Women", "SC Men", "SC Women")
# WHERE = "capitulo_6/webapp/" # local
WHERE = "/home/paulucicleberson/webapp/" # servidor
JSONDATA = "records.json"

# recupera a pagina html bruta
html = gazpacho.get(URL)
# transforma o html no obj soup
soup = gazpacho.Soup(html)
tables = soup.find("table")

# processa os dados do html
records = {}
for table, course in zip(RECORDS, COURSES):
    records[course] = {}
    for row in tables[table].find("tr", mode="all")[1:]:
        columns = row.find("td", mode="all")
        event = columns[0].text
        time = columns[1].text
        if "relay" not in event:
            records[course][event] = time

# parse do dict records em json e persiste em arquivo .json
with open(WHERE + JSONDATA, "w") as jf:
    json.dump(records, jf, indent=2)