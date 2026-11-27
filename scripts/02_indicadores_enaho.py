"""Paso 2: indicadores de educación, salud, vivienda y economía con la ENAHO 2022-2024.

Cada hogar o persona recibe el grupo minero de su distrito (paso 1). La ENAHO NO es
representativa por distrito, así que solo se comparan GRUPOS de distritos.
Salida: datos/hogares.csv.gz, datos/personas.csv.gz
"""
from pathlib import Path
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
E = RAIZ / "insumos" / "enaho"
OUT = RAIZ / "datos"
ANIOS = [2022, 2023, 2024]
K = ["anio", "conglome", "vivienda", "hogar"]

def leer(nombre):
    return pd.concat([pd.read_csv(E / f"{nombre}_{a}.csv.gz", dtype={"ubigeo": str, "conglome": str,
                      "vivienda": str, "hogar": str, "codperso": str}, low_memory=False) for a in ANIOS])

def si(s, *vals):
    """1 si el valor está en vals, 0 si es otro valor, NaN si falta."""
    return np.where(s.isna(), np.nan, s.isin(vals).astype(float))

dist = pd.read_csv(OUT / "distritos_clasificados.csv", dtype={"ubigeo": str})
dist = dist[["ubigeo", "grupo", "nivel_economico", "pobreza_2018"]]

def comunes(df):
    df["ubigeo"] = df.ubigeo.str.zfill(6)
    df["area"] = np.where(df.estrato <= 5, "Urbano", "Rural")
    df["region"] = df.dominio.map({1: "Costa", 2: "Costa", 3: "Costa", 4: "Sierra", 5: "Sierra",
                                   6: "Sierra", 7: "Selva", 8: "Lima Metropolitana"})
    return df.merge(dist, on="ubigeo", how="left")

# ---------------- Hogares: vivienda + economía ----------------
h = leer("hogar100")
h = h[h.result.isin([1, 2])]
s = leer("sumaria")[K + ["mieperho", "gashog2d", "inghog2d", "linea", "pobreza", "factor07"]]
h = h.drop(columns=["factor07"]).merge(s, on=K, how="inner")
h["agua_red_publica"] = si(h.p110, 1, 2)
h["desague_red_publica"] = si(h.p111a, 1, 2)
h["electricidad"] = si(h.p1121, 1)
h["internet"] = si(h.p1144, 1)
h["piso_de_tierra"] = si(h.p103, 6)
h["paredes_ladrillo"] = si(h.p102, 1)
h["hacinamiento"] = si(h.nbi2, 1)
h["pobre"] = si(h.pobreza, 1, 2)
h["pobre_extremo"] = si(h.pobreza, 1)
# gasto per cápita mensual dividido entre la línea de pobreza (1 = justo en la línea): no depende de la inflación
h["gasto_vs_linea"] = h.gashog2d / h.mieperho / 12 / h.linea
h["peso"] = h.factor07 * h.mieperho  # para resultados en personas
h = comunes(h)
cols_h = ["anio", "conglome", "vivienda", "hogar", "ubigeo", "area", "region", "grupo", "nivel_economico",
          "pobreza_2018", "factor07", "peso", "mieperho", "agua_red_publica", "desague_red_publica",
          "electricidad", "internet", "piso_de_tierra", "paredes_ladrillo", "hacinamiento", "pobre",
          "pobre_extremo", "gasto_vs_linea"]
h[cols_h].to_csv(OUT / "hogares.csv.gz", index=False, compression="gzip")

# ---------------- Personas: educación + salud + empleo ----------------
KP = K + ["codperso"]
p2 = leer("personas200")
res = ((p2.p204 == 1) & (p2.p205 == 2)) | ((p2.p204 == 2) & (p2.p206 == 1))
p2 = p2[res][KP + ["ubigeo", "dominio", "estrato", "p207", "p208a", "facpob07"]]

ed = leer("educacion300")
nivel = ed.p301a
anio_g = ed.p301b.fillna(ed.p301c).fillna(0)
base = nivel.map({1: 0, 2: 0, 3: 0, 4: 6, 5: 6, 6: 11, 7: 11, 8: 14, 9: 11, 10: 16, 11: 16})
extra = np.select([nivel == 3, nivel == 5, nivel == 7, nivel == 9, nivel == 11],
                  [anio_g.clip(0, 5), anio_g.clip(0, 4), anio_g.clip(0, 2), anio_g.clip(0, 4), anio_g.clip(0, 2)], 0)
ed["anios_educacion"] = base + extra
ed["secundaria_completa"] = np.where(nivel.isna() | (nivel == 12), np.nan, (nivel >= 6).astype(float))
# matrícula del año (p306). No uso "asiste" (p307) porque en enero-marzo hay vacaciones.
ed["matriculado"] = si(ed.p306, 1)
# p302 (¿sabe leer y escribir?) solo se pregunta a quien no terminó primaria; los demás saben leer
ed["analfabeto"] = np.where(nivel.between(4, 11), 0.0, si(ed.p302, 2))
ed = ed[KP + ["anios_educacion", "secundaria_completa", "matriculado", "analfabeto"]]

sa = leer("salud400")
seg = sa[[f"p419{i}" for i in range(1, 9)]]
sa["con_seguro"] = np.where(seg.isna().all(axis=1), np.nan, (seg == 1).any(axis=1).astype(float))
sa["essalud"] = si(sa.p4191, 1)
sa["sis"] = si(sa.p4195, 1)
sa["enfermedad_cronica"] = si(sa.p401, 1)
prob = (sa[["p4021", "p4022", "p4023", "p4024"]] == 1).any(axis=1)
sa["tuvo_problema_salud"] = np.where(sa.p4021.isna(), np.nan, prob.astype(float))
atendido = (sa[[f"p403{i}" for i in range(1, 10)]] == 1).any(axis=1)
sa["atendido_en_establecimiento"] = np.where(prob, atendido.astype(float), np.nan)
sa = sa[KP + ["con_seguro", "essalud", "sis", "enfermedad_cronica", "tuvo_problema_salud",
              "atendido_en_establecimiento"]]

em = leer("empleo500")
em = em[em.ocu500 == 1]
em["trabaja_en_mineria"] = np.where(em.p506r4.isna(), np.nan, em.p506r4.between(500, 999).astype(float))
em = em[KP + ["trabaja_en_mineria"]]

p = p2.merge(ed, on=KP, how="left").merge(sa, on=KP, how="left").merge(em, on=KP, how="left")
p = comunes(p)
p["edad"] = p.p208a
p.drop(columns=["p208a", "dominio", "estrato"]).to_csv(OUT / "personas.csv.gz", index=False, compression="gzip")
print("hogares:", len(h), " personas:", len(p))
print(h.groupby("grupo").agg(hogares=("hogar", "size"), distritos=("ubigeo", "nunique")))
