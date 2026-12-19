"""Offizielle BFS-Zahlen: Opfer vollendeter Tötungsdelikte im häuslichen Bereich (seit 2009).

Quelle ist die Datentabelle hinter der BFS-Grafik gr-d-19.02.05.01.50 (Datawrapper).
Die Spalten werden unverändert übernommen, damit die Seite auch bei neuen Jahrgängen funktioniert.
Wechselt das BFS die Grafik, die neue Adresse in DIAGRAMME eintragen.
"""
import csv
import gzip
import io

from common import hole, jetzt_iso, sicher_ausfuehren, speichere

DIAGRAMME = [
    "https://datawrapper.dwcdn.net/a4adf9229ca38b91c3ccf52646e14e55/{v}/dataset.csv",
]


def text_aus(daten):
    if daten[:2] == b"\x1f\x8b":
        daten = gzip.decompress(daten)
    for kodierung in ("utf-8-sig", "latin-1"):
        try:
            return daten.decode(kodierung)
        except UnicodeDecodeError:
            continue
    raise RuntimeError("Unbekannte Zeichenkodierung")


def sammeln():
    letzter_fehler = None
    for vorlage in DIAGRAMME:
        for v in range(6, 0, -1):  # neueste Version zuerst
            try:
                text = text_aus(hole(vorlage.format(v=v), versuche=1))
            except Exception as e:  # noqa: BLE001
                letzter_fehler = e
                continue
            trenn = ";" if text.count(";") > text.count(",") else ("\t" if text.count("\t") > text.count(",") else ",")
            zeilen = [z for z in csv.reader(io.StringIO(text), delimiter=trenn) if any(x.strip() for x in z)]
            kopf, daten = zeilen[0], zeilen[1:]
            reihen = []
            for z in daten:
                jahr = z[0].strip()[:4]
                if not jahr.isdigit():
                    continue
                werte = []
                for x in z[1:len(kopf)]:
                    x = x.strip().replace("'", "").replace("’", "")
                    try:
                        werte.append(float(x) if x not in ("", "-", "…") else None)
                    except ValueError:
                        werte.append(None)
                reihen.append({"jahr": int(jahr), "werte": werte})
            if len(reihen) >= 5:
                speichere("femizide/bfs_haeuslich.json", {
                    "aktualisiert": jetzt_iso(),
                    "quelle": "Bundesamt für Statistik (BFS), Polizeiliche Kriminalstatistik – Häusliche Gewalt: "
                              "Opfer von vollendeten Tötungsdelikten nach Geschlecht und Alter",
                    "link": "https://statistik.admin.ch/de/asset/36388238",
                    "serien": [k.strip() for k in kopf[1:]],
                    "jahre": sorted(reihen, key=lambda r: r["jahr"]),
                })
                return
    raise RuntimeError(f"BFS-Daten nicht gefunden ({letzter_fehler})")


if __name__ == "__main__":
    sicher_ausfuehren("bfs_haeuslich", sammeln, "BFS, Polizeiliche Kriminalstatistik")
