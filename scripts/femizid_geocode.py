"""Ergänzt fehlende Koordinaten von Femizid-Fällen (Gemeinde -> Kartenpunkt) über OpenStreetMap/Nominatim."""
import time

from common import jetzt_iso, lade, speichere
from femizid_bestaetigen import geocode

DATEI = "femizide/faelle.json"


def main():
    d = lade(DATEI, {"faelle": []}) or {"faelle": []}
    geaendert = 0
    for f in d["faelle"]:
        if f.get("lat") is None or f.get("lon") is None:
            lat, lon, genau = geocode(f.get("gemeinde") or "", f["kanton"])
            f["lat"], f["lon"], f["ortsgenauigkeit"] = round(lat, 4), round(lon, 4), genau
            geaendert += 1
            time.sleep(1)
    if geaendert:
        d["aktualisiert"] = jetzt_iso()
        speichere(DATEI, d)
    print(f"{geaendert} Fälle geokodiert")


if __name__ == "__main__":
    main()
