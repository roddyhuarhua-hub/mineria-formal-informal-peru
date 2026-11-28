"""Descarga ENAHO (INEI) y guarda solo las columnas que usa el análisis.

Uso:  python extraer_enaho.py            (años 2022 2023 2024)
Salida: crudos/ (zips) y enaho/<modulo>_<año>.csv.gz
"""
import io, re, sys, zipfile
from pathlib import Path
import urllib.request
import pandas as pd

AQUI = Path(__file__).resolve().parent
CRUDOS = AQUI / "crudos"; CRUDOS.mkdir(exist_ok=True)
SALIDA = AQUI / "enaho"; SALIDA.mkdir(exist_ok=True)

CODIGOS = {2022: "784", 2023: "906", 2024: "966"}
BASE = "https://proyectos.inei.gob.pe/iinei/srienaho/descarga/STATA/{c}-Modulo{m}.zip"

LLAVES = r"^(conglome|vivienda|hogar|codperso|ubigeo|dominio|estrato|a[nñ]o|mes|fac.*)$"
MODULOS = {
    "01": ("hogar100", r"^(result|p10[1-4].*|p110.*|p111.*|p112.*|p113.*|p114.*|nbi\d|latitud|longitud|altitud)$"),
    "02": ("personas200", r"^(p20[3-8].*)$"),
    "03": ("educacion300", r"^(p20[78].*|p300a|p301[abcd]?|p302.*|p303|p304a|p306|p307|p308a)$"),
    "04": ("salud400", r"^(p20[78].*|p401.*|p402.*|p403.*|p419.*)$"),
    "05": ("empleo500", r"^(p20[78].*|ocu500|ocupinf|emplpsec|p501|p506r4|p507|p510.*|p511a|p512a|p512b|p513t|p558a.*|i524a1|d529t|i530a|i538a1|d544t)$"),
    "34": ("sumaria", r"^(mieperho|totmieho|percepho|gashog2d|inghog2d|linea|linpe|pobreza|ld|estrsocial)$"),
}

def bajar(url, destino):
    if destino.exists() and destino.stat().st_size > 1000:
        return
    print("  bajando", url)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=600) as r, open(destino, "wb") as f:
        f.write(r.read())

def main(anios):
    for anio in anios:
        c = CODIGOS[anio]
        for m, (nombre, patron) in MODULOS.items():
            out = SALIDA / f"{nombre}_{anio}.csv.gz"
            if out.exists():
                print("ya existe", out.name); continue
            z = CRUDOS / f"{c}-Modulo{m}.zip"
            bajar(BASE.format(c=c, m=m), z)
            with zipfile.ZipFile(z) as zf:
                dtas = [n for n in zf.namelist() if n.lower().endswith(".dta")]
                # el archivo principal es el más grande
                dta = max(dtas, key=lambda n: zf.getinfo(n).file_size)
                df = pd.read_stata(io.BytesIO(zf.read(dta)), convert_categoricals=False)
            df.columns = [x.lower() for x in df.columns]
            keep = [x for x in df.columns if re.match(LLAVES, x) or re.match(patron, x)]
            df = df[keep]
            if "ubigeo" in df:
                df["ubigeo"] = df["ubigeo"].astype(str).str.strip().str.zfill(6)
            df.insert(0, "anio", anio)
            df.to_csv(out, index=False, compression="gzip")
            print(f"{anio} {nombre}: {len(df):,} filas, {len(keep)} columnas  ({dta})")

if __name__ == "__main__":
    anios = [int(a) for a in sys.argv[1:]] or [2022, 2023, 2024]
    main(anios)
