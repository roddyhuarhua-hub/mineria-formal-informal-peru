"""Paso 5: ¿cambian las conclusiones si muevo las definiciones?

Pruebas: umbral de REINFO (5, 10, 25 inscripciones), contar solo inscripciones
REINFO vigentes, y sacar a Lima Metropolitana. Indicadores clave, ajuste "zona y pobreza".
"""
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

RAIZ = Path(__file__).resolve().parents[1]
D, T = RAIZ / "datos", RAIZ / "tablas"
GR = ["Sin minería", "Solo formal", "Solo informal", "Formal + informal", "Presencia menor"]
dist = pd.read_csv(D / "distritos_clasificados.csv", dtype={"ubigeo": str})
h = pd.read_csv(D / "hogares.csv.gz", dtype={"ubigeo": str})
p = pd.read_csv(D / "personas.csv.gz", dtype={"ubigeo": str})
CLAVE = [("pobre", h, None, "peso"), ("desague_red_publica", h, None, "factor07"),
         ("agua_red_publica", h, None, "factor07"),
         ("secundaria_completa", p, "edad.between(25, 64)", "facpob07"),
         ("con_seguro", p, None, "facpob07"), ("atendido_en_establecimiento", p, None, "facpob07")]

def clasificar(col, umbral):
    f = dist.unidades_gran_mediana > 0
    i = dist[col] >= umbral
    sin = (~f) & (dist.reinfo_explotacion == 0) & (dist.unidades_pequena == 0)
    g = pd.Series("Presencia menor", index=dist.index)
    g[f & ~i] = "Solo formal"; g[~f & i] = "Solo informal"; g[f & i] = "Formal + informal"; g[sin] = "Sin minería"
    return dict(zip(dist.ubigeo, g))

PRUEBAS = [("REINFO ≥ 5", "reinfo_explotacion", 5, False), ("REINFO ≥ 10 (principal)", "reinfo_explotacion", 10, False),
           ("REINFO ≥ 25", "reinfo_explotacion", 25, False), ("Solo REINFO vigentes ≥ 10", "reinfo_vigente", 10, False),
           ("Principal, sin Lima Metropolitana", "reinfo_explotacion", 10, True)]
filas = []
for nombre, col, umbral, sin_lima in PRUEBAS:
    mapa = clasificar(col, umbral)
    for var, base, filtro, peso in CLAVE:
        df = base.query(filtro) if filtro else base
        df = df.dropna(subset=[var]).copy()
        if sin_lima:
            df = df[df.region != "Lima Metropolitana"]
        df["g"] = pd.Categorical(df.ubigeo.map(mapa), categories=GR)
        m = smf.wls(f"{var} ~ C(g) + C(area) + C(region) + C(nivel_economico) + C(anio)", data=df,
                    weights=df[peso]).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(df.ubigeo)[0]})
        for g in GR[1:4]:
            k = f"C(g)[T.{g}]"
            filas.append(dict(prueba=nombre, indicador=var, grupo=g, diferencia_pp=m.params[k] * 100,
                              p_valor=m.pvalues[k], distritos=len({u for u, v in mapa.items() if v == g})))
S = pd.DataFrame(filas)
S.round(4).to_csv(T / "sensibilidad.csv", index=False)
S["txt"] = S.diferencia_pp.round(1).astype(str) + np.where(S.p_valor < 0.05, "*", "")
print(S.pivot_table(index=["indicador", "grupo"], columns="prueba", values="txt", aggfunc="first").to_string())
