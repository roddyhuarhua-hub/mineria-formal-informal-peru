"""Paso 8: el IDH distrital oficial (PNUD Perú, 2017-2024) por grupo minero.

A diferencia de la ENAHO, el IDH del PNUD cubre los 1 874 distritos, e incluye la esperanza de vida.
Comparación: cada grupo frente a los distritos sin minería del MISMO departamento (efectos fijos de
departamento), ponderando por población. Sin Lima Metropolitana (provincia de Lima) ni Callao.
Para los casos emblemáticos, sin las ciudades de Cajamarca y Puerto Maldonado.
Salida: tablas/idh_*.csv, figuras/08_idh_pnud.png
"""
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

RAIZ = Path(__file__).resolve().parents[1]
T = RAIZ / "tablas"
idh = pd.read_csv(RAIZ / "insumos" / "pnud" / "idh_distrital.csv", dtype={"ubigeo": str})
dist = pd.read_csv(RAIZ / "datos" / "distritos_clasificados.csv", dtype={"ubigeo": str})[["ubigeo", "grupo"]]
src = (RAIZ / "scripts" / "06_casos_emblematicos.py").read_text(encoding="utf-8")
ns = {"__file__": str(RAIZ / "scripts" / "06_casos_emblematicos.py")}
exec(src.split("# comprobar")[0], ns)
GRAN, ORO = ns["GRAN"], ns["ORO"]
CIUDADES = {"060101", "170101"}

d = idh.merge(dist, on="ubigeo", how="left")
d = d[~d.ubigeo.str.startswith("1501") & ~d.ubigeo.str.startswith("07")]   # sin Lima Metropolitana ni Callao
d["caso"] = d.ubigeo.map({**{u: "Gran minería" for u in GRAN}, **{u: "Oro informal" for u in ORO}})
d.loc[d.grupo == "Sin minería", "caso"] = "Sin minería"
d["ingreso_log"] = np.log(d.ingreso_pc)

VARS = {"idh": ("IDH", 1), "esperanza_vida": ("Esperanza de vida (años)", 1),
        "anios_educacion": ("Años de educación", 1), "ingreso_pc": ("Ingreso por persona (S/ al mes)", 1)}

def comparar(df, col, cats, anio):
    x = df[(df.anio == anio) & df[col].isin(cats)].copy()
    x["c"] = pd.Categorical(x[col], categories=cats)
    filas = []
    for v, (etq, _) in VARS.items():
        m = smf.wls(f"{v} ~ C(c) + C(departamento)", data=x, weights=x.poblacion).fit(cov_type="HC1")
        for c in cats:
            s = x[x.c == c]
            f = dict(anio=anio, grupo=c, indicador=etq, variable=v, distritos=len(s),
                     promedio=np.average(s[v], weights=s.poblacion))
            if c != cats[0]:
                k = f"C(c)[T.{c}]"
                f.update(dif_mismo_departamento=m.params[k], ic_inf=m.conf_int().loc[k, 0],
                         ic_sup=m.conf_int().loc[k, 1], p_valor=m.pvalues[k])
            filas.append(f)
    return filas

G = ["Sin minería", "Solo formal", "Solo informal", "Formal + informal"]
CS = ["Sin minería", "Gran minería", "Oro informal"]
filas = []
for anio in (2017, 2024):
    filas += [dict(f, comparacion="grupos") for f in comparar(d, "grupo", G, anio)]
    filas += [dict(f, comparacion="casos") for f in comparar(d[~d.ubigeo.isin(CIUDADES)], "caso", CS, anio)]
R = pd.DataFrame(filas)
R.round(4).to_csv(T / "idh_por_grupo.csv", index=False)

# cambio 2017 -> 2024 (promedio ponderado del IDH)
w = d[d.anio.isin([2017, 2024])].copy()
w.loc[w.ubigeo.isin(CIUDADES), "caso"] = np.nan
cam = []
for col, cats in [("grupo", G), ("caso", CS)]:
    for c in cats:
        s = w[w[col] == c]
        v = {a: np.average(s[s.anio == a].idh, weights=s[s.anio == a].poblacion) for a in (2017, 2024)}
        cam.append(dict(grupo=c, idh_2017=v[2017], idh_2024=v[2024], cambio=v[2024] - v[2017]))
CAM = pd.DataFrame(cam).drop_duplicates("grupo")
CAM.round(4).to_csv(T / "idh_cambio_2017_2024.csv", index=False)

# ficha de los casos emblemáticos
F = d[(d.anio == 2024) & d.ubigeo.isin(list(GRAN) + list(ORO))][
    ["ubigeo", "caso", "departamento", "provincia", "distrito", "poblacion", "idh", "ranking",
     "esperanza_vida", "anios_educacion", "ingreso_pc"]].sort_values(["caso", "idh"], ascending=[True, False])
F.round(3).to_csv(T / "idh_casos_ficha_2024.csv", index=False)

pd.set_option("display.width", 220)
R2 = R[R.anio == 2024].copy()
R2["txt"] = R2.promedio.round(3).astype(str) + " (" + R2.dif_mismo_departamento.round(3).astype(str) + \
    np.where(R2.p_valor < 0.05, "*", "") + ")"
print(R2.pivot_table(index=["comparacion", "indicador"], columns="grupo", values="txt", aggfunc="first").to_string())
print(CAM.round(3).to_string(index=False))
print(F.round(3).to_string(index=False))

# ---------- Figura ----------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
COL = {"Solo formal": "#257de0", "Solo informal": "#f47230", "Formal + informal": "#00b894",
       "Gran minería": "#257de0", "Oro informal": "#f47230", "Sin minería": "#8a8a8a"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.spines.left": False, "axes.edgecolor": GRID,
                     "xtick.color": TXT2, "ytick.color": TXT, "ytick.major.size": 0})
FIL = [("grupos", "Solo formal", "Solo formal (41 distritos)"), ("grupos", "Solo informal", "Solo informal (235)"),
       ("grupos", "Formal + informal", "Formal + informal (47)"),
       ("casos", "Gran minería", "Gran minería: 9 sedes"), ("casos", "Oro informal", "Oro informal: 29 distritos")]
r24 = R[R.anio == 2024]
fig, axs = plt.subplots(1, 4, figsize=(15, 5.4), sharey=True)
ys = np.array([5.6, 4.6, 3.6, 1.6, 0.6])
for ax, (v, etq, k, xl) in zip(axs, [("idh", "IDH (puntos de 0 a 100)", 100, (-10, 10)),
                                     ("esperanza_vida", "Esperanza de vida (años)", 1, (-3, 3)),
                                     ("anios_educacion", "Años de educación", 1, (-2.5, 2.5)),
                                     ("ingreso_pc", "Ingreso por persona (S/ al mes)", 1, (-250, 250))]):
    ax.axvline(0, color="#999999", lw=1)
    for y, (comp, g, _) in zip(ys, FIL):
        r = r24[(r24.comparacion == comp) & (r24.variable == v) & (r24.grupo == g)].iloc[0]
        sig = r.p_valor < 0.05
        dd, lo, hi = r.dif_mismo_departamento * k, r.ic_inf * k, r.ic_sup * k
        ax.hlines(y, lo, hi, color=COL[g], lw=2.2, alpha=0.5)
        ax.scatter(dd, y, s=75, color=COL[g], alpha=1 if sig else 0.45, edgecolor="white", lw=1.2, zorder=3)
        txt = (f"{dd:+.0f}" if abs(dd) >= 10 or v == "idh" else f"{dd:+.1f}").replace(".", ",")
        txt = "0" if txt in ("+0", "-0", "+0,0", "-0,0") else txt
        ax.text(dd, y + 0.3, txt + ("*" if sig else ""), ha="center", fontsize=10,
                color=TXT if sig else TXT2, fontweight="bold" if sig else "normal")
    ax.set_title(etq, fontsize=12, fontweight="bold", loc="left")
    ax.set_xlim(*xl); ax.grid(axis="x", color=GRID); ax.set_axisbelow(True); ax.tick_params(axis="x", labelsize=9)
axs[0].set_yticks(ys, [n for _, _, n in FIL]); axs[0].set_ylim(0, 6.3)
fig.suptitle("Índice de Desarrollo Humano oficial (PNUD 2024): el oro informal se queda atrás",
             x=0.01, ha="left", y=0.99, fontsize=15, fontweight="bold")
fig.text(0.01, 0.915, "Diferencia frente a distritos sin minería del mismo departamento, ponderada por población. Cubre todos los "
         "distritos (no es una encuesta). Sin Lima Metropolitana ni Callao;\nlas dos filas de abajo son los casos emblemáticos, "
         "sin las ciudades de Cajamarca y Puerto Maldonado. * = diferencia clara; línea = intervalo 95 %.",
         fontsize=9.5, color=TXT2, va="top")
fig.subplots_adjust(top=0.78, bottom=0.12, left=0.15, right=0.99, wspace=0.12)
fig.text(0.01, 0.015, "Fuente: PNUD Perú, Informe sobre Desarrollo Humano 2025, Anexo 1 (IDH distrital 2017-2024); MINEM; INGEMMET.",
         fontsize=8, color=TXT2)
fig.savefig(RAIZ / "figuras" / "08_idh_pnud.png", dpi=200); plt.close(fig)
