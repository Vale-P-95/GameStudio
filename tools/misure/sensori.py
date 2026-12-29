#!/usr/bin/env python3
"""Temperature, uso e consumo di scheda video e processore durante una misura.

`Sensori` legge ogni 5 secondi in un filo a parte e scrive `sensori.csv`; `riassumi` ne ricava media e
massimo mentre la scheda lavora. Un sensore che manca resta vuoto e non ferma mai una misura.
Windows non dà la temperatura del processore: arriva da LibreHardwareMonitor, se è aperto con il suo
server web (http://localhost:8085). Senza, la colonna `cpu_gradi` resta vuota.
"""

import ctypes
import json
import re
import subprocess
import sys
import threading
import time
import urllib.request

OGNI = 5  # secondi
LAVORA = 50  # % di uso della scheda oltre cui si conta come lavoro
SCHEDA = {
    "gpu_gradi": "temperature.gpu", "gpu_uso": "utilization.gpu", "gpu_watt": "power.draw", "gpu_mhz": "clocks.gr",
    "gpu_memoria_mb": "memory.used",
}
COLONNE = [*SCHEDA, "cpu_gradi", "cpu_uso", "cpu_mhz", "ram_mb"]
MONITOR = "http://127.0.0.1:8085/data.json"


def numero(testo):
    trovato = re.search(r"-?\d+(?:[.,]\d+)?", str(testo))
    return float(trovato[0].replace(",", ".")) if trovato else None


def dalla_scheda():
    comando = ["nvidia-smi", "--query-gpu=" + ",".join(SCHEDA.values()), "--format=csv,noheader,nounits"]
    letto = subprocess.run(comando, capture_output=True, text=True, timeout=20, check=True).stdout
    return dict(zip(SCHEDA, map(numero, letto.strip().splitlines()[0].split(",")), strict=True))


def gradi_del_processore(ramo, dentro=False):
    """La temperatura dell'intero processore nell'albero di LibreHardwareMonitor, o None."""
    nome = str(ramo.get("Text", ""))
    dentro = dentro or "cpu" in str(ramo.get("ImageURL", "")).lower()
    if dentro and nome in ("CPU Package", "Core (Tctl/Tdie)") and "C" in str(ramo.get("Value", "")):
        return numero(ramo["Value"])
    for figlio in ramo.get("Children", []):
        gradi = gradi_del_processore(figlio, dentro)
        if gradi is not None:
            return gradi
    return None


def dal_monitor():
    with urllib.request.urlopen(MONITOR, timeout=2) as risposta:
        return {"cpu_gradi": gradi_del_processore(json.load(risposta))}


class Memoria(ctypes.Structure):
    _fields_ = [("lungo", ctypes.c_ulong), ("uso", ctypes.c_ulong)] + [
        (nome, ctypes.c_ulonglong) for nome in ("tutta", "libera", "pagine", "pagine_libere", "virtuale", "virtuale_libera", "altra")
    ]


class Valore(ctypes.Structure):
    _fields_ = [("stato", ctypes.c_ulong), ("numero", ctypes.c_double)]


class Processore:
    """Uso e frequenza veri del processore, dai contatori di Windows, e memoria occupata."""

    CONTATORI = {
        "cpu_uso": r"\Processor Information(_Total)\% Processor Time",
        "cpu_mhz": r"\Processor Information(_Total)\% Processor Performance",
        "base": r"\Processor Information(_Total)\Processor Frequency",
    }

    def __init__(self):
        self.pdh = ctypes.windll.pdh
        self.domanda = ctypes.c_void_p()
        self.pdh.PdhOpenQueryW(None, None, ctypes.byref(self.domanda))
        self.contatori = {}
        for nome, percorso in self.CONTATORI.items():
            uno = ctypes.c_void_p()
            if self.pdh.PdhAddEnglishCounterW(self.domanda, percorso, None, ctypes.byref(uno)) == 0:
                self.contatori[nome] = uno
        self.pdh.PdhCollectQueryData(self.domanda)

    def leggi(self):
        self.pdh.PdhCollectQueryData(self.domanda)
        letti = {}
        for nome, uno in self.contatori.items():
            valore = Valore()
            # 0x200: numero con la virgola; 0x8000: anche oltre il 100%, com'è la frequenza spinta.
            if self.pdh.PdhGetFormattedCounterValue(uno, 0x8200, None, ctypes.byref(valore)) == 0:
                letti[nome] = valore.numero
        base = letti.pop("base", None)
        if "cpu_mhz" in letti:
            letti["cpu_mhz"] = letti["cpu_mhz"] * base / 100 if base else None
        memoria = Memoria(lungo=ctypes.sizeof(Memoria))
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memoria))
        return letti | {"ram_mb": (memoria.tutta - memoria.libera) / 2**20}


class Sensori:
    """Da usare con `with`: legge finché dura il blocco."""

    def __init__(self, file):
        self.file = file
        self.fine = threading.Event()
        self.filo = threading.Thread(target=self._leggi, daemon=True)

    def __enter__(self):
        self.filo.start()
        return self

    def __exit__(self, *_):
        self.fine.set()
        self.filo.join(timeout=30)

    def _leggi(self):
        fonti = [dalla_scheda]
        try:
            dal_monitor()
            fonti.append(dal_monitor)
        except Exception:
            print("   temperatura del processore non registrata: LibreHardwareMonitor non è aperto", flush=True)
        if sys.platform == "win32":
            try:
                fonti.append(Processore().leggi)
            except Exception as errore:  # un sensore guasto non ferma una misura
                print("   processore non leggibile:", errore, flush=True)
        with self.file.open("w", encoding="utf-8") as scrive:
            scrive.write(",".join(["ora", *COLONNE]) + "\n")
            while not self.fine.wait(OGNI):
                letti = {}
                for fonte in fonti:
                    try:
                        letti |= fonte()
                    except Exception:  # manca un sensore: la colonna resta vuota
                        continue
                valori = ["" if letti.get(c) is None else f"{letti[c]:.1f}" for c in COLONNE]
                scrive.write(",".join([time.strftime("%Y-%m-%d %H:%M:%S"), *valori]) + "\n")
                scrive.flush()


def riassumi(file):
    """Media e massimo di ogni sensore mentre la scheda lavora; i sensori che mancano non ci sono."""
    if not file.is_file():
        return {}
    righe = [riga.split(",") for riga in file.read_text(encoding="utf-8").splitlines()[1:]]
    letti = [dict(zip(COLONNE, map(numero, riga[1:]), strict=False)) for riga in righe]
    letti = [r for r in letti if (r.get("gpu_uso") or 0) > LAVORA]
    esito = {}
    for colonna in COLONNE:
        valori = [r[colonna] for r in letti if r.get(colonna) is not None]
        if valori:
            esito[colonna] = {"media": round(sum(valori) / len(valori), 1), "max": round(max(valori), 1)}
    return esito


if __name__ == "__main__":
    from pathlib import Path

    prova = Path(sys.argv[1])
    with Sensori(prova):
        time.sleep(float(sys.argv[2]))
    print(prova.read_text(encoding="utf-8"), riassumi(prova))
