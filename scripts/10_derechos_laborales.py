"""Paso 10: derechos laborales (ENAHO 2022-2024, módulo de empleo).

Indicadores (ocupados de 14 años a más, salvo que se diga otra cosa):
- Empleo informal: variable oficial del INEI (ocupinf). El INEI no la publicó en el módulo 2024, así que
  este indicador usa solo 2022-2023 (75,7 % y 73,9 % a nivel nacional, igual que las cifras oficiales).
- Sin afiliación a un sistema de pensiones (AFP u ONP).
- Asalariados sin contrato (empleados, obreros y trabajadores del hogar).
- Jornada de más de 48 horas a la semana (el máximo legal).
- Trabajo adolescente: % de adolescentes de 14 a 17 años que trabajan.
- Además, entre quienes trabajan en minería: empleo informal y sin pensión.

Comparación igual que en el paso 3 (grupos: zonas parecidas y nivel de pobreza) y el paso 6 (casos emblemáticos:
zonas parecidas, sin Lima ni las ciudades de Cajamarca y Puerto Maldonado). Errores agrupados por distrito.
Salida: tablas/derechos_laborales.csv
"""
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

RAIZ = Path(__file__).resolve().parents[1]
I, D, T = RAIZ / "insumos" / "enaho", RAIZ / "datos", RAIZ / "tablas"
src = (RAIZ / "scripts" / "06_casos_emblematicos.py").read_text(encoding="utf-8")
ns = {"__file__": str(RAIZ / "scripts" / "06_casos_emblematicos.py")}
exec(src.split("# comprobar")[0], ns)
GRAN, ORO = ns["GRAN"], ns["ORO"]
CIUDADES = {"060101", "170101"}

e = pd.concat([pd.read_csv(I / f"empleo500_{a}.csv.gz", low_memory=False) for a in (2022, 2023, 2024)],
              ignore_index=True)
K = ["anio", "conglome", "vivienda", "hogar"]
h = pd.read_csv(D / "hogares.csv.gz", dtype={"ubigeo": str})[K + ["ubigeo", "area", "region", "grupo", "nivel_economico"]]
e = e.drop(columns=["ubigeo"]).merge(h, on=K, how="inner")

ocu = e.ocu500.eq(1)
asal = e.p507.isin([3, 4, 6])
e["empleo_informal"] = np.where(ocu & e.ocupinf.notna(), e.ocupinf.eq(1), np.nan)
e["sin_pension"] = np.where(ocu, e.p558a5.eq(5), np.nan)
e["sin_contrato"] = np.where(ocu & asal & e.p511a.notna(), e.p511a.eq(7), np.nan)
e["jornada_mas_48"] = np.where(ocu & e.p513t.notna(), e.p513t > 48, np.nan)
e["trabajo_adolescente"] = np.where(e.p208a.between(14, 17), ocu, np.nan)
mine = ocu & e.p506r4.between(500, 999)
e["minero_informal"] = np.where(mine & e.ocupinf.notna(), e.ocupinf.eq(1), np.nan)
e["minero_sin_pension"] = np.where(mine, e.p558a5.eq(5), np.nan)
for v in ["empleo_informal", "sin_pension", "sin_contrato", "jornada_mas_48", "trabajo_adolescente",
          "minero_informal", "minero_sin_pension"]:
    e[v] = e[v].astype(float)

IND = {"empleo_informal": "Empleo informal (%, 2022-2023)", "sin_pension": "Sin pensión (AFP u ONP, %)",
       "sin_contrato": "Asalariados sin contrato (%)", "jornada_mas_48": "Jornada de más de 48 horas (%)",
       "trabajo_adolescente": "Adolescentes de 14 a 17 años que trabajan (%)",
       "minero_informal": "Mineros con empleo informal (%, 2022-2023)", "minero_sin_pension": "Mineros sin pensión (%)"}

# validación contra la cifra oficial
for a in (2022, 2023):
    s = e[(e.anio == a) & e.empleo_informal.notna()]
    print(f"Empleo informal {a} (hogares del análisis): {np.average(s.empleo_informal, weights=s.fac500a):.1%}")

GR = ["Sin minería", "Solo formal", "Solo informal", "Formal + informal", "Presencia menor"]
CS = ["Sin minería", "Gran minería", "Oro informal"]
e["caso"] = e.ubigeo.map({**{u: "Gran minería" for u in GRAN}, **{u: "Oro informal" for u in ORO}})
e.loc[e.grupo == "Sin minería", "caso"] = "Sin minería"


def correr(df, col, cats, extra, comp):
    filas = []
    for v, etq in IND.items():
        x = df.dropna(subset=[v, col]).copy()
        x = x[x[col].isin(cats)]
        x["g"] = pd.Categorical(x[col], categories=cats)
        m = smf.wls(f"{v} ~ C(g){extra}", data=x, weights=x.fac500a).fit(
            cov_type="cluster", cov_kwds={"groups": pd.factorize(x.ubigeo)[0]})
        for g in cats:
            s = x[x.g == g]
            f = dict(comparacion=comp, grupo=g, variable=v, indicador=etq, personas=len(s), distritos=s.ubigeo.nunique(),
                     promedio=np.average(s[v], weights=s.fac500a) * 100 if len(s) else np.nan)
            k = f"C(g)[T.{g}]"
            if k in m.params:
                f.update(diferencia=m.params[k] * 100, ic_inf=m.conf_int().loc[k, 0] * 100,
                         ic_sup=m.conf_int().loc[k, 1] * 100, p_valor=m.pvalues[k])
            filas.append(f)
    return filas


sin_lima = ~e.ubigeo.str.startswith("1501") & ~e.ubigeo.str.startswith("07")
R = pd.DataFrame(
    correr(e, "grupo", GR, " + C(area) + C(region) + C(nivel_economico) + C(anio)", "grupos") +
    correr(e[sin_lima & ~e.ubigeo.isin(CIUDADES)], "caso", CS, " + C(area) + C(region) + C(anio)", "casos"))
R.round(4).to_csv(T / "derechos_laborales.csv", index=False)

pd.set_option("display.width", 230)
R["txt"] = R.promedio.round(1).astype(str) + np.where(R.diferencia.notna(),
    " (" + R.diferencia.round(1).astype(str) + np.where(R.p_valor < 0.05, "*", "") + ")", "")
print(R.pivot_table(index="indicador", columns="grupo", values="txt", aggfunc="first")
      [["Sin minería", "Solo formal", "Solo informal", "Formal + informal", "Gran minería", "Oro informal"]].to_string())
print(R[R.variable.str.startswith("minero")][["comparacion", "grupo", "variable", "personas"]].to_string(index=False))
