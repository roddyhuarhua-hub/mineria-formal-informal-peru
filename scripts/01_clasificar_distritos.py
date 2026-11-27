"""Paso 1: clasificar los 1 874 distritos según su presencia minera.

Formal  = distrito con al menos una unidad metálica del RÉGIMEN GENERAL (gran y
          mediana minería) con producción en 2023 o 2024 (MINEM).
Informal = distrito con 10 o más inscripciones de explotación en el REINFO
          (INGEMMET, corte 06-nov-2026).
"""
import unicodedata, re
from pathlib import Path
import pandas as pd
import geopandas as gpd

RAIZ = Path(__file__).resolve().parents[1]
INS = RAIZ / "insumos" / "mineria"
OUT = RAIZ / "datos"; OUT.mkdir(exist_ok=True)
UMBRAL_REINFO = 10
# nombres que el MINEM escribe distinto al INEI
ALIAS = {"SANTA BARBARA DE CARHUACAYAN": "120807", "SAN FRANCISCO DE ASIS DE YARUSYACAN": "190108"}
# Las filas con distrito "-" (oro de "REGION PUNO", "MADRE DE DIOS"...) son producción
# declarada por región, no una unidad minera: se excluyen.

def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    s = re.sub(r"[^A-Z ]", " ", s.upper())
    return re.sub(r"\s+", " ", s).strip()

pob = pd.read_csv(INS / "mapa_pobreza_2018.csv", dtype={"ubigeo": str})
pob["ubigeo"] = pob.ubigeo.str.zfill(6)
pob["pobreza_2018"] = (pob.pobreza_ic95_inf + pob.pobreza_ic95_sup) / 2  # punto medio del IC 95 %
pob["clave"] = pob.departamento.map(norm) + "|" + pob.provincia.map(norm) + "|" + pob.distrito.map(norm)
pob["clave_dd"] = pob.departamento.map(norm) + "|" + pob.distrito.map(norm)

geo = gpd.read_file(RAIZ / "insumos" / "limites" / "distritos.geojson")[["IDDIST", "geometry"]]
geo = geo.rename(columns={"IDDIST": "ubigeo"})

def a_ubigeo(df, dep, prov, dist, lon=None, lat=None):
    """Une por nombre (dep|prov|dist, luego dep|dist); si falla y hay coordenadas, por ubicación."""
    k = df[dep].map(norm) + "|" + df[prov].map(norm) + "|" + df[dist].map(norm)
    u = k.map(pob.drop_duplicates("clave").set_index("clave").ubigeo)
    k2 = df[dep].map(norm) + "|" + df[dist].map(norm)
    unicos = pob.groupby("clave_dd").filter(lambda g: len(g) == 1).set_index("clave_dd").ubigeo
    u = u.fillna(k2.map(unicos))
    u = u.fillna(df[dist].map(norm).map(ALIAS))
    if lon is not None:
        falta = u.isna() & df[lon].notna()
        if falta.any():
            pts = gpd.GeoDataFrame(df[falta], geometry=gpd.points_from_xy(df.loc[falta, lon], df.loc[falta, lat]), crs=4326)
            j = gpd.sjoin(pts, geo, predicate="within", how="left")
            u.loc[falta] = j.groupby(level=0).ubigeo.first()
    return u

# --- Formal: producción metálica, régimen general -------------------------------------------
prod = pd.concat([pd.read_csv(INS / f"produccion_unidades_{a}.csv") for a in (2023, 2024)])
prod["ubigeo"] = a_ubigeo(prod, "departamento", "provincia", "distrito")
print("MINEM sin ubigeo:", prod.ubigeo.isna().sum(), "de", len(prod))
met = prod[(prod.tipo == "metalica") & (prod.acumulado_anual > 0)]
gm = met[met.estrato == "RÉGIMEN GENERAL"].groupby("ubigeo").agg(
    unidades_gran_mediana=("unidad", "nunique"),
    minerales=("mineral", lambda s: ", ".join(sorted(set(s)))))
ppm = met[met.estrato != "RÉGIMEN GENERAL"].groupby("ubigeo").agg(unidades_pequena=("unidad", "nunique"))

# --- Informal: REINFO ---------------------------------------------------------------------------
rei = pd.read_csv(INS / "reinfo.csv")
rei["ubigeo"] = a_ubigeo(rei, "DEPARTAMENTO", "PROVINCIA", "DISTRITO", "lon", "lat")
print("REINFO sin ubigeo:", rei.ubigeo.isna().sum(), "de", len(rei))
est = pd.read_csv(INS / "oefa_concesiones_reinfo.csv", dtype=str)[["ID_CM_UEA", "ESTADO_REINFO"]]
est = est.drop_duplicates("ID_CM_UEA").set_index("ID_CM_UEA").ESTADO_REINFO
rei["estado"] = rei.ID_UNIDAD.astype(str).map(est)
rx = rei[rei.TIPO_ACT == "EXPLOTACION"]
inf = rx.groupby("ubigeo").agg(reinfo_explotacion=("OBJECTID", "size"),
                                reinfo_vigente=("estado", lambda s: (s == "VIGENTE").sum()))
inf["reinfo_beneficio"] = rei[rei.TIPO_ACT == "BENEFICIO"].groupby("ubigeo").size()

# --- Ilegal (OEFA, solo referencia: cobertura muy parcial) -------------------------------------
ile = pd.read_csv(INS / "ilegal_mineria_ilegal_gores.csv", dtype={"UBIGEO": str})
ppo = pd.read_csv(INS / "ilegal_principios_oportunidad.csv", dtype={"UBIGEO": str})
ileg = pd.concat([ile.UBIGEO, ppo.UBIGEO]).str.zfill(6).value_counts().rename("alertas_ilegal_oefa")
pam = pd.read_csv(INS / "oefa_pasivos_ambientales_2025.csv", dtype={"UBIGEO": str})
pam = pam.UBIGEO.str.zfill(6).value_counts().rename("pasivos_ambientales")

d = pob[["ubigeo", "departamento", "provincia", "distrito", "poblacion_proy_2020",
         "pobreza_ic95_inf", "pobreza_ic95_sup", "pobreza_2018", "ubicacion_pobreza_ranking", "grupo_robusto"]].set_index("ubigeo")
d = d.join([gm, ppm, inf, ileg, pam])
for c in ["unidades_gran_mediana", "unidades_pequena", "reinfo_explotacion", "reinfo_vigente",
          "reinfo_beneficio", "alertas_ilegal_oefa", "pasivos_ambientales"]:
    d[c] = d[c].fillna(0).astype(int)
d["reinfo_x1000hab"] = d.reinfo_explotacion / d.poblacion_proy_2020 * 1000

f = d.unidades_gran_mediana > 0
i = d.reinfo_explotacion >= UMBRAL_REINFO
sin = (~f) & (d.reinfo_explotacion == 0) & (d.unidades_pequena == 0)
d["grupo"] = "Presencia menor"
d.loc[f & ~i, "grupo"] = "Solo formal"
d.loc[~f & i, "grupo"] = "Solo informal"
d.loc[f & i, "grupo"] = "Formal + informal"
d.loc[sin, "grupo"] = "Sin minería"
# nivel económico: quintil del ranking de pobreza 2018 (Q1 = 20 % más pobre)
d["nivel_economico"] = pd.qcut(d.ubicacion_pobreza_ranking, 5,
                               labels=["Q1 más pobre", "Q2", "Q3", "Q4", "Q5 menos pobre"])
d.reset_index().to_csv(OUT / "distritos_clasificados.csv", index=False)
print(d.grupo.value_counts())
print(pd.crosstab(d.grupo, d.nivel_economico))
