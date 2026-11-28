"""Paso 9: impactos sociales y ambientales que se miden en el territorio (no en los hogares).

Unidad: el distrito (1 874). Para cada indicador comparo cada grupo minero con los distritos sin minería
del MISMO departamento (efectos fijos de departamento, errores robustos HC1). Sin Lima Metropolitana ni Callao.
Los casos emblemáticos (gran minería vs. oro informal) se comparan igual, sin las ciudades de Cajamarca
y Puerto Maldonado.

Indicadores
- Conflictos: Defensoría del Pueblo, reportes mensuales 2015-2026 (base propia, ver insumos/conflictos).
  Solo casos ubicados a nivel de distrito (los provinciales o regionales no se pueden asignar a un distrito).
- Pasivos ambientales mineros (OEFA, 2025): labores, relaves y residuos abandonados.
- Calidad del agua de ríos (monitoreo del OEFA) y denuncias ambientales (SINADA): scripts/09a_agua_y_denuncias.py.

Salida: datos/territorio.csv, tablas/impactos_territorio.csv
"""
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

RAIZ = Path(__file__).resolve().parents[1]
I, D, T = RAIZ / "insumos", RAIZ / "datos", RAIZ / "tablas"

dist = pd.read_csv(D / "distritos_clasificados.csv", dtype={"ubigeo": str})
src = (RAIZ / "scripts" / "06_casos_emblematicos.py").read_text(encoding="utf-8")
ns = {"__file__": str(RAIZ / "scripts" / "06_casos_emblematicos.py")}
exec(src.split("# comprobar")[0], ns)
GRAN, ORO = ns["GRAN"], ns["ORO"]
CIUDADES = {"060101", "170101"}

# ---------- conflictos (Defensoría) ----------
c = pd.read_csv(I / "conflictos" / "casos_defensoria_2015_2026.csv.gz", dtype={"ubigeo": str})
c = c[c.nivel_ubicacion.eq("distrito") & c.socioambiental]
min_ = c[c.actividad.eq("Minería")]
conf = pd.DataFrame({
    "meses_conflicto_minero": min_.groupby("ubigeo").periodo.nunique(),
    "meses_conflicto_otro": c[~c.actividad.eq("Minería")].groupby("ubigeo").periodo.nunique(),
}).reset_index().rename(columns={"index": "ubigeo"})

# ---------- pasivos ambientales mineros (OEFA 2025) ----------
pas = pd.read_csv(I / "mineria" / "oefa_pasivos_ambientales_2025.csv", dtype={"UBIGEO": str}, encoding="utf-8-sig")
pas = pas.groupby(pas.UBIGEO.str.zfill(6)).size().rename("pasivos").reset_index().rename(columns={"UBIGEO": "ubigeo"})

d = dist[["ubigeo", "departamento", "provincia", "distrito", "grupo", "poblacion_proy_2020"]].merge(
    conf, on="ubigeo", how="left").merge(pas, on="ubigeo", how="left")
for v in ["meses_conflicto_minero", "meses_conflicto_otro", "pasivos"]:
    d[v] = d[v].fillna(0)
d["conflicto_minero"] = (d.meses_conflicto_minero > 0) * 100.0
d["anios_conflicto_minero"] = d.meses_conflicto_minero / 12
d["con_pasivos"] = (d.pasivos > 0) * 100.0

# ---------- agua y denuncias (OEFA): se agregan si ya están los datos ----------
# lo produce scripts/09a_agua_y_denuncias.py
d = d.merge(pd.read_csv(D / "agua_distritos.csv", dtype={"ubigeo": str}), on="ubigeo", how="left")

d["caso"] = d.ubigeo.map({**{u: "Gran minería" for u in GRAN}, **{u: "Oro informal" for u in ORO}})
d.loc[d.grupo == "Sin minería", "caso"] = "Sin minería"
d = d[~d.ubigeo.str.startswith("1501") & ~d.ubigeo.str.startswith("07")]   # sin Lima Metropolitana ni Callao
d.to_csv(D / "territorio.csv", index=False)

VARS = {
    "conflicto_minero": "Tuvo un conflicto minero (% de distritos)",
    "anios_conflicto_minero": "Años con conflicto minero activo",
    "con_pasivos": "Tiene pasivos ambientales mineros (% de distritos)",
    "pasivos": "Pasivos ambientales mineros (número)",
}
VARS.update({
    "con_denuncia_minera": "Tuvo una denuncia ambiental contra la minería (% de distritos)",
    "denuncias_mineras_x10mil": "Denuncias ambientales contra la minería por 10 000 habitantes",
    "agua_excede_metal": "Muestras de río que superan el ECA de riego en algún metal (%, distritos monitoreados)",
})

GR = ["Sin minería", "Solo formal", "Solo informal", "Formal + informal"]
CS = ["Sin minería", "Gran minería", "Oro informal"]


def comparar(df, col, cats, comp):
    x = df[df[col].isin(cats)].copy()
    x["c"] = pd.Categorical(x[col], categories=cats)
    filas = []
    for v, etq in VARS.items():
        y = x.dropna(subset=[v])
        m = smf.ols(f"{v} ~ C(c) + C(departamento)", data=y).fit(cov_type="HC1")
        for g in cats:
            s = y[y.c == g]
            f = dict(comparacion=comp, grupo=g, variable=v, indicador=etq, distritos=len(s), promedio=s[v].mean())
            if g != cats[0]:
                k = f"C(c)[T.{g}]"
                f.update(dif_mismo_departamento=m.params[k], ic_inf=m.conf_int().loc[k, 0],
                         ic_sup=m.conf_int().loc[k, 1], p_valor=m.pvalues[k])
            filas.append(f)
    return filas


R = pd.DataFrame(comparar(d, "grupo", GR, "grupos") +
                 comparar(d[~d.ubigeo.isin(CIUDADES)], "caso", CS, "casos"))
R.round(4).to_csv(T / "impactos_territorio.csv", index=False)

pd.set_option("display.width", 220)
R["txt"] = R.promedio.round(2).astype(str) + np.where(R.dif_mismo_departamento.notna(),
    " (" + R.dif_mismo_departamento.round(2).astype(str) + np.where(R.p_valor < 0.05, "*", "") + ")", "")
print(R.pivot_table(index="indicador", columns="grupo", values="txt", aggfunc="first")
      [GR[1:] + CS[1:] + ["Sin minería"]].to_string())
print("\nCasos mineros de la Defensoría ubicados por distrito:", min_.drop_duplicates(["caso", "ubigeo"]).shape[0],
      "| distritos con algún conflicto minero:", int((d.meses_conflicto_minero > 0).sum()))
