"""Downloads the CC0 height scans of real bark used as fine grain by make_bark.py.

Usage: python fetch_scans.py [out_dir]   (default /tmp/bark_scans, about 1 GB, not versioned)
Source: Poly Haven (https://polyhaven.com/license, CC0). Only the scans named in barks.json.
"""

import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

API = "https://api.polyhaven.com/files/"


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "texture-tool"})
    with urllib.request.urlopen(request, timeout=120) as answer:
        return answer.read()


def fetch(name, out):
    path = out / f"{name}_Displacement.png"
    if not path.exists():
        files = json.loads(get(API + name))
        path.write_bytes(get(files["Displacement"]["4k"]["png"]["url"]))
    return f"{path} {path.stat().st_size / 1e6:.0f} MB"


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/bark_scans")
    out.mkdir(parents=True, exist_ok=True)
    barks = json.loads((Path(__file__).parent / "barks.json").read_text())["barks"]
    names = sorted({b["scan"]["name"] for b in barks.values() if "scan" in b})
    with ThreadPoolExecutor(6) as pool:
        for line in pool.map(lambda name: fetch(name, out), names):
            print(line)


if __name__ == "__main__":
    main()
