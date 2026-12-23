# hilfsfunktionen.py
# ------------------
# Gemeinsame Hilfsfunktionen für die Notebooks
#   01_Datenaufbereitung_KANTON und 01_Datenaufbereitung_STADT.
#
# Diese Datei muss im selben Ordner liegen wie die Notebooks.
# Sie wird in der Import-Zelle der Notebooks mit:
#   from hilfsfunktionen import erstelle_versionierte_gdb, exportiere_layer_in_gdb
# geladen

# Anmerkung: Der gesamte Python-Code wurde erstellt mit Claude (Anthropic), Version Fable 5.2 (2026): Anthropic, San Francisco, https://claude.ai.

import re
import pyogrio
from geopandas.array import GeometryDtype


def erstelle_versionierte_gdb(output_dir, basisname):
    """
    Erzeugt den Pfad für eine neue, fortlaufend nummerierte Output-GDB,
    z.B. basisname_v001.gdb, basisname_v002.gdb, ...
    Bestehende Versionen werden nie überschrieben: Es wird immer die höchste
    vorhandene Nummer gesucht und um 1 erhöht.

    Rückgabe: (Pfad zur neuen GDB, Versionskürzel wie "v003")
    """
    # Suchmuster: Dateiname beginnt mit basisname, dann "_v", dann genau drei Ziffern, dann ".gdb"
    pattern = re.compile(rf"^{re.escape(basisname)}_v(\d{{3}})\.gdb$")

    # Alle bereits vorhandenen Versionsnummern einsammeln
    vorhandene_versionen = []
    for path in output_dir.glob(f"{basisname}_v*.gdb"):
        match = pattern.match(path.name)
        if match:
            vorhandene_versionen.append(int(match.group(1)))

    # Nächste freie Nummer bestimmen (wenn noch nichts da ist: 1)
    neue_version = max(vorhandene_versionen, default=0) + 1
    version_tag = f"v{neue_version:03d}"          # z.B. 3 -> "v003"
    output_gdb = output_dir / f"{basisname}_{version_tag}.gdb"

    return output_gdb, version_tag


# Schreibt einen GeoDataFrame als Layer in die Output-GDB.
# geometrie_spalte: Name der Geometriespalte, die exportiert werden soll
# (ein GeoDataFrame kann mehrere Geometriespalten haben, in der GDB darf pro Layer nur eine stehen).
# Der Layername erhält das Versionskürzel angehängt, z.B. "Stadt_GF_2026_Gebaeude_v003".
# Bricht ab, falls dieser Layername in der GDB bereits existiert, damit nichts
# überschrieben wird.
# Hinweis: Int64-Spalten (z.B. EGID, stznr) werden vom OpenFileGDB-Treiber als Float64
# geschrieben. Das ist bekannt und wird beim Einlesen in Notebook 02 rückgängig gemacht.
#

def exportiere_layer_in_gdb(gdf, output_gdb, layer_name, version_tag, geometrie_spalte,
                            driver="OpenFileGDB"):

    # Kopie, damit der Original-DataFrame im Notebook unverändert bleibt
    export_gdf = gdf.copy()

    # 1) Gewünschte Geometriespalte aktiv setzen, alle anderen Geometriespalten entfernen
    export_gdf = export_gdf.set_geometry(geometrie_spalte)
    andere_geometrie_spalten = [
        col for col in export_gdf.columns
        if isinstance(export_gdf[col].dtype, GeometryDtype) and col != geometrie_spalte
    ]
    export_gdf = export_gdf.drop(columns=andere_geometrie_spalten)

    # 2) Technische Spalten entfernen, die GDAL/ArcGIS selbst verwaltet oder die vom
    #    Spatial Join übrig geblieben sind
    export_gdf = export_gdf.drop(columns=["Shape_Area", "Shape_Length", "index_right"],
                                 errors="ignore")

    # 3) Kategoriespalten (z.B. GF_KLASSE) in normalen Text umwandeln,
    #    weil der GDB-Treiber den pandas-Typ "category" nicht kennt
    for col in export_gdf.select_dtypes(include="category").columns:
    # astype(object) statt astype(str): fehlende Werte bleiben fehlend (None), statt zum Text "nan" zu werden
        export_gdf[col] = export_gdf[col].astype(object).where(export_gdf[col].notna(), None)

    # 4) Versionskürzel als eigene Spalte anhängen, damit jeder Layer weiss, aus welchem
    #    Skriptdurchlauf er stammt
    export_gdf["output_version"] = version_tag

    # 5) Sicherheitsprüfung: Layer darf noch nicht existieren
    if output_gdb.exists():
        vorhandene_layer = pyogrio.list_layers(output_gdb)[:, 0].tolist()
        if layer_name in vorhandene_layer:
            raise FileExistsError(
                f"Layer '{layer_name}' existiert bereits in {output_gdb}. "
                "Export wird abgebrochen, damit nichts überschrieben wird."
            )

    # 6) Schreiben: "w" legt die GDB neu an, "a" hängt einen Layer an eine bestehende GDB an
    mode = "a" if output_gdb.exists() else "w"
    export_gdf.to_file(output_gdb, layer=layer_name, driver=driver,
                       engine="pyogrio", mode=mode)

    print(f"  Gespeichert: {output_gdb.name} / {layer_name} ({len(export_gdf)} Zeilen)")
