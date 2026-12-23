# Geschossflächenbestände von Stadt und Kanton Zürich im Vergleich

Notebooks zur Masterarbeit in GIScience (Universität Zürich, GEO 511). Sie bereiten den Geschossflächenbestand des Kantons Zürich (Geschossflächenmodell des ARE, Stand des Bestands 31.12.2025) und den Geschossflächenbestand der Stadt Zürich (mapGeschossnutzung, Stand 31.07.2026) auf, verknüpfen beide über den EGID auf Gebäudeebene und vergleichen sie stadtweit, nach statistischer Zone, nach BZO-Zonentyp und in den Verdichtungsgebieten nach kommunalem Richtplan SlöBA.

## Inhalt

| Datei | Zweck |
|---|---|
| `01_Datenaufbereitung_KANTON_V4.ipynb` | Kantonale Lieferungen (Kanton Gesamt und Kanton Anrechenbar) prüfen, statistische Zone zuweisen, exportieren |
| `01_Datenaufbereitung_STADT_V1.ipynb` | Städtische Lieferung prüfen, Stadt Gesamt bilden, statistische Zone zuweisen, exportieren |
| `02_Datenexploration_Vergleich_Stadt_Kanton_V5.ipynb` | Vergleich der Bestände: Vollständigkeit, Werte pro Gebäude, räumliche Analyse, Aggregationsebenen |
| `Hilfsfunktionen.py` | Versionierte GDB anlegen und Layer exportieren, wird von allen drei Notebooks importiert |
| `requirements.txt` | Python-Pakete mit Versionen |

Jedes Notebook beginnt mit einer Markdown-Zelle zu Zweck, Input, Ablauf und Output.

## Ablauf

Die beiden Notebooks 01 sind voneinander unabhängig. 02 braucht die Exporte beider Notebooks 01.

1. **01 Kanton** schreibt `KANTON/PROCESSED/Kanton_GBF_2025_mitEGID_Processed_vNNN.gdb`
2. **01 Stadt** schreibt `STADT/PROCESSED/Stadt_mapGN_2026_Processed_vNNN.gdb`
3. **02 Datenexploration_Vergleich** liest diese beiden GDB und schreibt `VERGLEICH/PROCESSED/Vergleich_Stadt_Kanton_vNNN.gdb` mit drei Layern und neun CSV-Tabellen

**Exportschalter:** Jedes Notebook schreibt nur, wenn in Zelle 2 `EXPORTIEREN = True` gesetzt ist. Jeder Export legt eine neue Version an (v001, v002, …), bestehende Versionen werden nicht überschrieben.

**Versionen nachführen:** Welche Versionen 02 liest, steht von Hand in dessen Zelle 2: `kanton_gdb` (aktuell v008) und `stadt_gdb` (aktuell v005). Nach einem neuen Export in einem Notebook 01 müssen diese Angaben angepasst werden.

Die Zellen bauen aufeinander auf. Nach Änderungen das Notebook mit *Run All* neu durchlaufen lassen.

## Daten

Die Daten sind nicht Teil dieses Repositorys. Es sind Lieferungen von Stadt und Kanton Zürich, die nicht öffentlich sind. Die Notebooks erwarten diese Struktur:

```
Daten/
├── KANTON/
│   ├── RAW/          GFB_2021-2025_1.gdb (Gesamtbestand), GFB_kataster_V4.gdb (anrechenbarer Bestand)
│   └── PROCESSED/    Export von 01 Kanton
├── STADT/
│   ├── RAW/          Bestand_mapGN_2026.gdb
│   │                 Geschossnutzung_NichtNutzbar.csv
│   │                 Statistische_Zonen_Geopackage/Statistische_Zonen.gpkg
│   │                 BZO/BZO_Zonen.gpkg
│   │                 GWR-Daten/GWR_20260731.csv
│   │                 Strassenparzellen_aktuell.gdb
│   │                 Verdichtungsgebiete/Kommunaler_Richtplan_SLOEBA.gpkg
│   └── PROCESSED/    Export von 01 Stadt
└── VERGLEICH/
    └── PROCESSED/    Export von 02
```

**Pfade:** Die Pfade stehen als absolute Windows-Pfade in Zelle 2 jedes Notebooks (`BASE_DATA_DIR` in den Notebooks 01, `daten_dir` in 02). 01 Kanton enthält zusätzlich je einen festen Pfad zu den statistischen Zonen und zum Zonenplan. Auf einem anderen Rechner müssen diese Zeilen angepasst werden.

## Umgebung einrichten

Die Notebooks wurden mit Python 3.11.15 in einer conda-Umgebung ausgeführt. `requirements.txt` enthält die dort installierten Versionen der Pakete, die die Notebooks importieren.

**Mit conda**

```
conda create -n masterarbeit -c conda-forge python=3.11
conda activate masterarbeit
pip install -r requirements.txt
```

**Ohne conda**

```
py -3.11 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**Kernel für VS Code und Jupyter registrieren**

```
python -m ipykernel install --user --name masterarbeit --display-name "Python (masterarbeit)"
```

Danach in VS Code oben rechts im Notebook den Kernel «Python (masterarbeit)» wählen. `Hilfsfunktionen.py` muss im selben Ordner liegen wie die Notebooks.

## Konventionen

- **Vier Bestände:** Kanton Gesamt, Kanton Anrechenbar, Stadt Gesamt und Stadt Anrechenbar. Stadt Anrechenbar heisst in den Rohdaten und teils noch im Code «GebäudeAktuell».
- **Zwei Vergleichspaare:** Paar 1 vergleicht Stadt Anrechenbar mit Kanton Anrechenbar, Paar 2 Stadt Gesamt mit Kanton Gesamt.
- **Vorzeichen:** Differenz immer Stadt minus Kanton. Negativ heisst Kanton höher, positiv Stadt höher.
- **Relative Differenz:** bezogen auf den Mittelwert beider Werte, begrenzt auf −200 bis +200 %.
- **Grössenklassen:** Grenzen bei 35, 200, 650 und 2'000 m², die obere Grenze gehört zur Klasse. In allen Notebooks gleich.
- **Koordinatensystem:** CH1903+ / LV95 (EPSG:2056).
