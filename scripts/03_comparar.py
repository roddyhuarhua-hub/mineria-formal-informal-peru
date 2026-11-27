"""Paso 3: comparar los grupos de distritos.

Dos lecturas para cada indicador:
  A) Promedio simple de cada grupo (con intervalo de confianza 95 %).
  B) Diferencia frente a "Sin minería" comparando zonas parecidas: mismo área
     (urbano/rural), misma región natural, mismo nivel de pobreza 2018 y mismo año.
Errores estándar agrupados por distrito (el distrito es la unidad que se clasifica).
Salida: tablas/*.csv
"""
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

RAIZ = Path(__file__).resolve().parents[1]
D = RAIZ / "datos"; T = RAIZ / "tablas"; T.mkdir(exist_ok=True)
GRUPOS = ["Sin minería", "Solo formal", "Solo informal", "Formal + informal", "Presencia menor"]

h = pd.read_csv(D / "hogares.csv.gz", dtype={"ubigeo": str})
p = pd.read_csv(D / "personas.csv.gz", dtype={"ubigeo": str})

# (tema, variable, etiqueta, base, filtro, peso)
IND = [
    ("Economía", "pobre", "Pobreza monetaria (% personas)", h, None, "peso"),
    ("Economía", "pobre_extremo", "Pobreza extrema (% personas)", h, None, "peso"),
    ("Economía", "gasto_vs_linea", "Gasto por persona / línea de pobreza (veces)", h, None, "peso"),
    ("Economía", "trabaja_en_mineria", "Ocupados que trabajan en minería (%)", p, None, "facpob07"),
    ("Economía", "essalud", "Afiliados a EsSalud, señal de empleo formal (%)", p, None, "facpob07"),
    ("Educación", "anios_educacion", "Años de estudio (25-64 años)", p, "edad.between(25, 64)", "facpob07"),
    ("Educación", "secundaria_completa", "Secundaria completa (25-64 años, %)", p, "edad.between(25, 64)", "facpob07"),
    ("Educación", "matriculado", "Matriculados (12-16 años, %)", p, "edad.between(12, 16)", "facpob07"),
    ("Educación", "analfabeto", "Analfabetismo (15+ años, %)", p, "edad >= 15", "facpob07"),
    ("Salud", "con_seguro", "Con algún seguro de salud (%)", p, None, "facpob07"),
    ("Salud", "sis", "Afiliados al SIS (%)", p, None, "facpob07"),
    ("Salud", "enfermedad_cronica", "Con enfermedad crónica (%)", p, None, "facpob07"),
    ("Salud", "atendido_en_establecimiento", "Se atendió en un establecimiento cuando enfermó (%)", p, None, "facpob07"),
    ("Vivienda", "agua_red_publica", "Agua por red pública (% hogares)", h, None, "factor07"),
    ("Vivienda", "desague_red_publica", "Desagüe por red pública (% hogares)", h, None, "factor07"),
    ("Vivienda", "electricidad", "Electricidad (% hogares)", h, None, "factor07"),
    ("Vivienda", "internet", "Internet en casa (% hogares)", h, None, "factor07"),
    ("Vivienda", "piso_de_tierra", "Piso de tierra (% hogares)", h, None, "factor07"),
    ("Vivienda", "hacinamiento", "Hacinamiento (% hogares)", h, None, "factor07"),
]
PORC = lambda v: v not in ("anios_educacion", "gasto_vs_linea")

def ajustar(df, var, peso, formula_extra):
    df = df.dropna(subset=[var, "grupo"]).copy()
    df["g"] = pd.Categorical(df.grupo, categories=GRUPOS)
    m = smf.wls(f"{var} ~ C(g){formula_extra}", data=df, weights=df[peso]).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(df.ubigeo)[0]})
    return m, df

filas, difs, nivel = [], [], []
for tema, var, etq, base, filtro, peso in IND:
    df = base.query(filtro) if filtro else base
    k = 100 if PORC(var) else 1
    # A) promedios por grupo
    m, dd = ajustar(df, var, peso, " - 1")
    ci = m.conf_int()
    for g in GRUPOS:
        nombre = f"C(g)[{g}]"
        sub = dd[dd.grupo == g]
        filas.append(dict(tema=tema, indicador=etq, variable=var, grupo=g, valor=m.params[nombre] * k,
                          ic_inf=ci.loc[nombre, 0] * k, ic_sup=ci.loc[nombre, 1] * k,
                          observaciones=len(sub), distritos=sub.ubigeo.nunique()))
    # B) diferencias frente a Sin minería, en zonas parecidas
    #    B1: misma área, región y año.  B2: además, mismo nivel de pobreza 2018.
    for ajuste, extra in [("zona", " + C(area) + C(region) + C(anio)"),
                          ("zona y pobreza", " + C(area) + C(region) + C(nivel_economico) + C(anio)")]:
        m, dd = ajustar(df, var, peso, extra)
        ci = m.conf_int()
        for g in GRUPOS[1:]:
            nombre = f"C(g)[T.{g}]"
            difs.append(dict(tema=tema, indicador=etq, variable=var, ajuste=ajuste, grupo=g,
                             diferencia=m.params[nombre] * k, ic_inf=ci.loc[nombre, 0] * k,
                             ic_sup=ci.loc[nombre, 1] * k, p_valor=m.pvalues[nombre]))
    # C) promedios por grupo y nivel económico
    dd = df.dropna(subset=[var, "grupo"])
    for (g, n), sub in dd.groupby(["grupo", "nivel_economico"]):
        nivel.append(dict(tema=tema, indicador=etq, variable=var, grupo=g, nivel_economico=n,
                          valor=np.average(sub[var], weights=sub[peso]) * k,
                          observaciones=len(sub), distritos=sub.ubigeo.nunique()))

A = pd.DataFrame(filas); B = pd.DataFrame(difs); N = pd.DataFrame(nivel)
B["lectura"] = np.where(B.p_valor < 0.05, np.where(B.diferencia > 0, "más alto", "más bajo"), "sin diferencia clara")
A.round(3).to_csv(T / "promedios_por_grupo.csv", index=False)
B.round(4).to_csv(T / "diferencias_ajustadas.csv", index=False)
N.round(3).to_csv(T / "por_nivel_economico.csv", index=False)
pd.set_option("display.width", 250)
print(A.pivot(index="indicador", columns="grupo", values="valor")[GRUPOS].round(1).to_string())
for aj in ["zona", "zona y pobreza"]:
    b = B[B.ajuste == aj]
    b = b.assign(txt=b.diferencia.round(1).astype(str) + np.where(b.p_valor < 0.05, " *", ""))
    print("\nAjuste:", aj)
    print(b.pivot(index="indicador", columns="grupo", values="txt")[GRUPOS[1:]].to_string())

# D) Todos los distritos (no solo la muestra ENAHO): pobreza 2018 por grupo, dentro del mismo departamento
dist = pd.read_csv(D / "distritos_clasificados.csv", dtype={"ubigeo": str})
dist["g"] = pd.Categorical(dist.grupo, categories=GRUPOS)
m = smf.wls("pobreza_2018 ~ C(g) + C(departamento)", data=dist, weights=dist.poblacion_proy_2020).fit(cov_type="HC1")
ci = m.conf_int()
P = pd.DataFrame([dict(grupo=g, distritos=(dist.grupo == g).sum(),
                       pobreza_2018_promedio=np.average(dist.loc[dist.grupo == g, "pobreza_2018"],
                                                        weights=dist.loc[dist.grupo == g, "poblacion_proy_2020"]),
                       diferencia_mismo_departamento=m.params.get(f"C(g)[T.{g}]", 0.0),
                       ic_inf=ci.loc[f"C(g)[T.{g}]", 0] if g != GRUPOS[0] else 0.0,
                       ic_sup=ci.loc[f"C(g)[T.{g}]", 1] if g != GRUPOS[0] else 0.0) for g in GRUPOS])
P.round(2).to_csv(T / "pobreza_2018_todos_los_distritos.csv", index=False)
print("\n", P.round(1).to_string())
