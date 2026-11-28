"""Paso 9a: calidad del agua de ríos y lagunas (monitoreo del OEFA) y denuncias ambientales (SINADA) por distrito.

Agua
- Fuente: OEFA, datos abiertos, "Componente ambiental Agua" de sus evaluaciones (EAT, EAC, EAF, EAS, IPASH, ISIM),
  2013-2023. Solo agua natural superficial (ríos, quebradas, lagunas) y metales TOTALES.
- Una muestra = un punto en una fecha. La muestra "supera el ECA" si algún metal pasa el Estándar de Calidad
  Ambiental para Agua, Categoría 3 (riego de vegetales y bebida de animales), D.S. 004-2017-MINAM.
  Resultados bajo el límite de detección ("<0,001") se cuentan como que no superan.
- El OEFA no monitorea al azar: va donde hay operaciones o denuncias. Por eso la comparación es solo entre
  distritos con monitoreo, y lo que mide es "cuando se mide, ¿qué tan seguido se encuentra agua contaminada?".
- Las coordenadas vienen en UTM (zonas 17, 18 y 19, WGS84); se ubican en su distrito con el mapa de límites.

Denuncias
- SINADA (OEFA) 2019 - feb 2025: denuncias ambientales registradas, con departamento/provincia/distrito.

Salida: datos/agua_muestras.csv.gz, datos/agua_distritos.csv
"""
from pathlib import Path
import re, unicodedata
import numpy as np
import pandas as pd
import geopandas as gpd

RAIZ = Path(__file__).resolve().parents[1]
AMB, D = RAIZ / "insumos" / "ambiente", RAIZ / "datos"

# ECA agua, D.S. 004-2017-MINAM (mg/L)
ECA_RIEGO = {"Arsénico": 0.1, "Cadmio": 0.01, "Cobre": 0.2, "Mercurio": 0.001, "Plomo": 0.05, "Zinc": 2.0}
ECA_POTABLE = {"Arsénico": 0.01, "Cadmio": 0.005, "Cobre": 2.0, "Mercurio": 0.002, "Plomo": 0.05, "Zinc": 5.0}  # Cat. 1-A2

a = pd.concat([pd.read_csv(f, dtype=str).assign(fuente=f.name.split(".")[0])
               for f in sorted(AMB.glob("agua_*.csv*"))], ignore_index=True)
a["par"] = a["Parámetro"].str.strip()
a = a[a["Procedencia de la Muestra"].isin(["Agua natural superficial", "Agua superficial"])
      & a.par.isin(ECA_RIEGO) & a["Unidad de medida"].str.strip().eq("mg/L")
      & a["Tipo de análisis"].str.contains("totales", case=False, na=False)
      & a.Zona.isin(["17", "18", "19"])]
txt = a.Valor.str.replace(",", ".").str.strip()
a["bajo_limite"] = txt.str.startswith("<")
a["valor"] = pd.to_numeric(txt.str.lstrip("<>").str.strip(), errors="coerce")
a = a.dropna(subset=["valor"])
a.loc[a.bajo_limite, "valor"] = 0.0
a["sup_riego"] = a.valor > a.par.map(ECA_RIEGO)
a["sup_potable"] = a.valor > a.par.map(ECA_POTABLE)

# UTM -> lon/lat por zona (hemisferio sur)
for c in ["Este", "Norte"]:
    a[c] = pd.to_numeric(a[c], errors="coerce")
a = a.dropna(subset=["Este", "Norte"])
pts = []
for z, s in a.groupby("Zona"):
    g = gpd.GeoSeries(gpd.points_from_xy(s.Este, s.Norte), crs=f"EPSG:327{z}").to_crs(4326)
    pts.append(pd.DataFrame({"lon": g.x.values, "lat": g.y.values}, index=s.index))
a = a.join(pd.concat(pts))

geo = gpd.read_file(RAIZ / "insumos" / "limites" / "distritos.geojson")[["IDDIST", "geometry"]]
gp = gpd.GeoDataFrame(a[["lon", "lat"]].drop_duplicates(), geometry=gpd.points_from_xy(
    a[["lon", "lat"]].drop_duplicates().lon, a[["lon", "lat"]].drop_duplicates().lat), crs=4326)
gp = gpd.sjoin(gp, geo, predicate="within", how="left")[["lon", "lat", "IDDIST"]].drop_duplicates(["lon", "lat"])
a = a.merge(gp, on=["lon", "lat"], how="left").rename(columns={"IDDIST": "ubigeo"})
a = a.dropna(subset=["ubigeo"])

a["anio"] = a.Fecha.str[:4]
m = (a.groupby(["fuente", "Número de informe", "Nombre del punto", "Fecha", "ubigeo"])
       .agg(lon=("lon", "first"), lat=("lat", "first"), sup_riego=("sup_riego", "any"),
            sup_potable=("sup_potable", "any"))
       .reset_index())
# qué metal supera (para describir)
por_metal = a[a.sup_riego].groupby(["fuente", "Número de informe", "Nombre del punto", "Fecha"]).par.agg(
    lambda s: ", ".join(sorted(set(s))))
m = m.merge(por_metal.rename("metales_sobre_eca").reset_index(), how="left",
            on=["fuente", "Número de informe", "Nombre del punto", "Fecha"])
m.to_csv(D / "agua_muestras.csv.gz", index=False)

ad = m.groupby("ubigeo").agg(agua_puntos=("Nombre del punto", "nunique"), agua_muestras=("Fecha", "size"),
                             agua_excede_metal=("sup_riego", "mean"), agua_excede_potable=("sup_potable", "mean"))
ad[["agua_excede_metal", "agua_excede_potable"]] *= 100

# ---------- SINADA ----------
def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z ]", " ", s).split() and " ".join(re.sub(r"[^A-Z ]", " ", s).split())

dist = pd.read_csv(D / "distritos_clasificados.csv", dtype={"ubigeo": str})
dist["k"] = dist.departamento.map(norm) + "|" + dist.provincia.map(norm) + "|" + dist.distrito.map(norm)
si = pd.read_csv(AMB / "sinada.csv", dtype=str)
si["k"] = si.DEPARTAMENTO.map(norm) + "|" + si.PROVINCIA.map(norm) + "|" + si.DISTRITO.map(norm)
si = si.merge(dist[["k", "ubigeo"]], on="k", how="left")
print(f"SINADA: {len(si)} denuncias, {si.ubigeo.notna().mean():.1%} ubicadas en su distrito")
si["minera"] = si["ACTIVIDAD ECONOMICA"].str.upper().str.contains("MINER", na=False)
si["agua"] = pd.to_numeric(si.AGUA, errors="coerce").eq(1)
sd = si.dropna(subset=["ubigeo"]).groupby("ubigeo").agg(
    denuncias=("k", "size"), denuncias_mineras=("minera", "sum"),
    denuncias_mineras_agua=("minera", lambda s: (s & si.loc[s.index, "agua"]).sum()))

out = dist[["ubigeo", "poblacion_proy_2020"]].set_index("ubigeo").join(ad).join(sd)
for c in ["denuncias", "denuncias_mineras", "denuncias_mineras_agua"]:
    out[c] = out[c].fillna(0)
out["denuncias_mineras_x10mil"] = out.denuncias_mineras / out.poblacion_proy_2020 * 1e4
out["con_denuncia_minera"] = (out.denuncias_mineras > 0) * 100.0
out.drop(columns="poblacion_proy_2020").reset_index().to_csv(D / "agua_distritos.csv", index=False)

print(f"Agua: {len(m)} muestras en {m['Nombre del punto'].nunique()} puntos de {m.ubigeo.nunique()} distritos; "
      f"{m.sup_riego.mean():.1%} supera el ECA de riego en algún metal")
print(a[a.sup_riego].par.value_counts().to_string())
