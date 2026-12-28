"""Prepara le richieste per Higgsfield dal file dei prompt.

Uso: python3 richieste.py PROMPT.md USCITA.json 1 2 3 8 5b
"""
import json
import re
import sys

MATERIALI = "1224f1c9-ed55-47d1-a268-82074ca5e0f3"
LOCANDA = "eb237978-98d1-4ead-a2c2-4114005754fb"
CASA = "22278d68-8372-43f2-80df-56bf06597fec"
# tavola: allegati in ordine (scatto del modello grigio, materiali, stanza già approvata)
TAVOLE = {
    "1": ["1af8894a-fdaa-4c38-a4a5-00ed65037f45", MATERIALI, LOCANDA],
    "2": ["3f87b6d8-17f4-4d9d-802f-ddde42786239", MATERIALI, LOCANDA],
    "2b": ["bbe95f1b-bf4c-4a9e-9195-30800f355597", "3f87b6d8-17f4-4d9d-802f-ddde42786239"],  # la tavola 2 da correggere
    "3": ["af698d9e-5e35-4465-b87b-2196f37bf0e9", MATERIALI, LOCANDA],
    "4": ["2f06d470-e66d-447c-9e13-854a900965df", MATERIALI, CASA],
    "5": ["f7c5a0a2-97eb-4704-8a18-e87a33250991", MATERIALI, CASA],
    "5b": ["237660d8-9413-4b03-9f02-b06a01454938"],  # la tavola 5 da correggere
    "6": ["073bf095-714f-4a52-bdf1-2ce5de26f508", MATERIALI, "49be16f2-7425-4e0b-a0a0-cae553728b71"],
    "7": ["b767db5f-ca1e-414e-ad5b-4d3f60614a9c", MATERIALI, "75d06d73-ff10-4b52-bbce-40aef57d4bdd"],
    # la tavola 8 riprende le finiture delle tavole 6, 7 e 4
    "8": ["d8e12444-296c-463d-9be8-4f81575eef2b", MATERIALI, "edbfb38d-018c-4c65-b93a-c57e95d7c89f",
          "3dedd710-dca9-40cd-bb72-b61a80d45258", "fd9a8cf8-94b5-4fbb-a859-4e7a29cb0e39"],
}

testo = open(sys.argv[1], encoding="utf-8").read()
base = re.search(r"## Base comune.*?```text\n(.*?)```", testo, re.S).group(1).strip()
richieste = []
for i, n in enumerate(sys.argv[3:]):
    corpo = re.search(rf"## {n}\. .*?```text\n(.*?)```", testo, re.S).group(1).strip()
    richieste.append({"index": i, "params": {
        "model": "gpt_image_2_6", "aspect_ratio": "16:9", "resolution": "2k", "use_case": "edit" if n.endswith("b") else "places",
        "prompt": corpo if n.endswith("b") else base + "\n" + corpo,
        "medias": [{"role": "image_references", "value": v} for v in TAVOLE[n]]}})
json.dump({"requests": richieste}, open(sys.argv[2], "w", encoding="utf-8"))
print([(n, len(r["params"]["prompt"])) for n, r in zip(sys.argv[3:], richieste)])
