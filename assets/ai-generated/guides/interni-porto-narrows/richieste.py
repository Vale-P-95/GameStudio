"""Prepara le richieste per Higgsfield dal file dei prompt: python3 richieste.py PROMPT.md USCITA.json"""
import json
import re
import sys

MATERIALI = "1224f1c9-ed55-47d1-a268-82074ca5e0f3"
RIF = {"locanda": "eb237978-98d1-4ead-a2c2-4114005754fb", "casa": "22278d68-8372-43f2-80df-56bf06597fec",
       "rimessa": "49be16f2-7425-4e0b-a0a0-cae553728b71", "loggia": "75d06d73-ff10-4b52-bbce-40aef57d4bdd"}
# numero della tavola: (scatto del modello grigio, stanza)
TAVOLE = {4: ("2f06d470-e66d-447c-9e13-854a900965df", "casa"), 5: ("f7c5a0a2-97eb-4704-8a18-e87a33250991", "casa"),
          6: ("073bf095-714f-4a52-bdf1-2ce5de26f508", "rimessa"), 7: ("b767db5f-ca1e-414e-ad5b-4d3f60614a9c", "loggia")}

testo = open(sys.argv[1], encoding="utf-8").read()
base = re.search(r"## Base comune.*?```text\n(.*?)```", testo, re.S).group(1).strip()
richieste = []
for n, (scatto, stanza) in TAVOLE.items():
    corpo = re.search(rf"## {n}\. .*?```text\n(.*?)```", testo, re.S).group(1).strip()
    richieste.append({"index": n, "params": {
        "model": "gpt_image_2_6", "aspect_ratio": "16:9", "resolution": "2k", "use_case": "places", "prompt": base + "\n" + corpo,
        "medias": [{"role": "image_references", "value": v} for v in (scatto, MATERIALI, RIF[stanza])]}})
json.dump({"requests": richieste}, open(sys.argv[2], "w", encoding="utf-8"))
print([(r["index"], len(r["params"]["prompt"])) for r in richieste])
