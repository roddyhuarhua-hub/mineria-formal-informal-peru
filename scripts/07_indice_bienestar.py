"""Paso 7: índice de bienestar multidimensional (inspirado en el IDH, pero NO es el IDH).

El IDH oficial combina salud (esperanza de vida), educación e ingreso. La ENAHO no mide esperanza de vida,
así que aquí la salud se aproxima con el acceso a seguro, y se agrega una dimensión de vivienda.
Cada hogar recibe 4 dimensiones entre 0 y 1, y el índice es su media geométrica (como el IDH):
  Educación: años de estudio promedio de los adultos de 25+ años del hogar / 16
  Salud:     proporción de miembros con algún seguro de salud
  Vivienda:  promedio de agua por red pública, desagüe por red pública, electricidad y piso que no es de tierra
  Ingreso:   gasto por persona respecto de la línea de pobreza, en logaritmos, entre 0,25 y 5 veces la línea
Salida: tablas/indice_bienestar_*.csv, figuras/07_indice_bienestar.png
"""
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

RAIZ = Path(__file__).resolve().parents[1]
D, T = RAIZ / "datos", RAIZ / "tablas"
K = ["anio", "conglome", "vivienda", "hogar"]
h = pd.read_csv(D / "hogares.csv.gz", dtype={"ubigeo": str, "conglome": str, "vivienda": str, "hogar": str})
p = pd.read_csv(D / "personas.csv.gz", dtype={"ubigeo": str, "conglome": str, "vivienda": str, "hogar": str})

edu = p[p.edad >= 25].groupby(K).anios_educacion.mean().rename("edu_anios")
sal = p.groupby(K).con_seguro.mean().rename("sal_seguro")
h = h.merge(edu, on=K, how="left").merge(sal, on=K, how="left")
h["d_educacion"] = (h.edu_anios / 16).clip(0, 1)
h["d_salud"] = h.sal_seguro
h["d_vivienda"] = pd.concat([h.agua_red_publica, h.desague_red_publica, h.electricidad, 1 - h.piso_de_tierra], axis=1).mean(axis=1, skipna=False)
h["d_ingreso"] = ((np.log(h.gasto_vs_linea) - np.log(0.25)) / (np.log(5) - np.log(0.25))).clip(0, 1)
DIM = ["d_educacion", "d_salud", "d_vivienda", "d_ingreso"]
h = h.dropna(subset=DIM)
h["indice"] = np.exp(np.log(h[DIM].clip(lower=0.01)).mean(axis=1))
h = h[h.region != "Lima Metropolitana"]  # sin Lima ni Callao, como pidió el análisis de casos
print("hogares con índice (sin Lima):", len(h))

# casos emblemáticos (mismas listas del paso 6)
import importlib.util
spec = importlib.util.spec_from_file_location("p6", RAIZ / "scripts" / "06_casos_emblematicos.py")
src = (RAIZ / "scripts" / "06_casos_emblematicos.py").read_text(encoding="utf-8")
ns = {"__file__": str(RAIZ / "scripts" / "06_casos_emblematicos.py")}
exec(src.split("# comprobar")[0], ns)   # solo define GRAN y ORO
GRAN, ORO = ns["GRAN"], ns["ORO"]
CIUDADES = {"060101", "170101"}
h["caso"] = h.ubigeo.map({**{u: "Gran minería" for u in GRAN}, **{u: "Oro informal" for u in ORO}})
h.loc[h.grupo == "Sin minería", "caso"] = "Sin minería"

ETQ = {"indice": "Índice de bienestar", "d_educacion": "Educación", "d_salud": "Salud (seguro)",
       "d_vivienda": "Vivienda", "d_ingreso": "Ingreso"}
filas = []
for comp, col, cats, datos in [
        ("grupos", "grupo", ["Sin minería", "Solo formal", "Solo informal", "Formal + informal"], h),
        ("casos", "caso", ["Sin minería", "Gran minería", "Oro informal"], h[~h.ubigeo.isin(CIUDADES)])]:
    df = datos.dropna(subset=[col]).copy()
    df = df[df[col].isin(cats)]
    df["c"] = pd.Categorical(df[col], categories=cats)
    for v in ["indice"] + DIM:
        m = smf.wls(f"{v} ~ C(c) + C(area) + C(region) + C(anio)", data=df, weights=df.peso).fit(
            cov_type="cluster", cov_kwds={"groups": pd.factorize(df.ubigeo)[0]})
        for c in cats:
            s = df[df.c == c]
            fila = dict(comparacion=comp, dimension=ETQ[v], grupo=c, promedio=np.average(s[v], weights=s.peso),
                        hogares=len(s), distritos=s.ubigeo.nunique())
            if c != cats[0]:
                k = f"C(c)[T.{c}]"
                fila.update(diferencia_zonas_parecidas=m.params[k], ic_inf=m.conf_int().loc[k, 0],
                            ic_sup=m.conf_int().loc[k, 1], p_valor=m.pvalues[k])
            filas.append(fila)
R = pd.DataFrame(filas)
R.round(4).to_csv(T / "indice_bienestar.csv", index=False)
R["txt"] = R.promedio.round(3).astype(str) + " (" + R.diferencia_zonas_parecidas.round(3).astype(str) + \
    np.where(R.p_valor < 0.05, "*", "") + ")"
pd.set_option("display.width", 220)
print(R.pivot_table(index=["comparacion", "dimension"], columns="grupo", values="txt", aggfunc="first").to_string())

# ---------- Figura ----------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
COL = {"Solo formal": "#257de0", "Solo informal": "#f47230", "Formal + informal": "#00b894",
       "Gran minería": "#257de0", "Oro informal": "#f47230"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.spines.left": False, "axes.edgecolor": GRID,
                     "xtick.color": TXT2, "ytick.color": TXT, "ytick.major.size": 0})
FIL = [("grupos", "Solo formal"), ("grupos", "Solo informal"), ("grupos", "Formal + informal"),
       ("casos", "Gran minería"), ("casos", "Oro informal")]
NOM = {"Solo formal": "Solo formal (41 distritos)", "Solo informal": "Solo informal (235)",
       "Formal + informal": "Formal + informal (47)", "Gran minería": "Gran minería: 9 sedes",
       "Oro informal": "Oro informal: 20 distritos"}
DIMS = ["Índice de bienestar", "Educación", "Salud (seguro)", "Vivienda", "Ingreso"]
fig, axs = plt.subplots(1, 5, figsize=(15, 5.6), sharey=True)
ys = np.array([5.6, 4.6, 3.6, 1.6, 0.6])
for ax, dim in zip(axs, DIMS):
    ax.axvline(0, color="#999999", lw=1)
    ax.axhspan(2.4, 2.8, color="white")
    for y, (comp, g) in zip(ys, FIL):
        r = R[(R.comparacion == comp) & (R.dimension == dim) & (R.grupo == g)].iloc[0]
        sig = r.p_valor < 0.05
        d, lo, hi = r.diferencia_zonas_parecidas * 100, r.ic_inf * 100, r.ic_sup * 100
        ax.hlines(y, lo, hi, color=COL[g], lw=2.2, alpha=0.5)
        ax.scatter(d, y, s=70, color=COL[g], alpha=1 if sig else 0.45, edgecolor="white", lw=1.2, zorder=3)
        ax.text(d, y + 0.28, f"{d:+.0f}".replace("+0", "0").replace("-0", "0") + ("*" if sig else ""),
                ha="center", fontsize=10, color=TXT if sig else TXT2, fontweight="bold" if sig else "normal")
    ax.set_title(dim, fontsize=12, fontweight="bold", loc="left")
    ax.set_xlim(-20, 12); ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    ax.tick_params(axis="x", labelsize=9)
axs[0].set_yticks(ys, [NOM[g] for _, g in FIL])
axs[0].set_ylim(0, 6.3)
fig.text(0.01, 0.075, "Las dos filas de abajo son los casos emblemáticos (sin las ciudades de Cajamarca y Puerto Maldonado).", fontsize=9, color=TXT2)
fig.suptitle("El desarrollo no es solo ingreso: un índice de bienestar con 4 dimensiones", x=0.01, ha="left",
             y=0.99, fontsize=15, fontweight="bold")
fig.text(0.01, 0.915, "Diferencia frente a distritos sin minería de zonas parecidas, en puntos de un índice de 0 a 100. "
         "Inspirado en el IDH (media geométrica de dimensiones), pero no es el IDH oficial:\nla salud se mide con el acceso a "
         "seguro porque la ENAHO no tiene esperanza de vida. Sin Lima ni Callao. * = diferencia clara; línea = intervalo 95 %.",
         fontsize=9.5, color=TXT2, va="top")
fig.subplots_adjust(top=0.78, bottom=0.14, left=0.15, right=0.99, wspace=0.12)
fig.text(0.01, 0.015, "Fuente: INEI, ENAHO 2022-2024 (87 374 hogares fuera de Lima); MINEM; INGEMMET (REINFO).", fontsize=8, color=TXT2)
fig.savefig(RAIZ / "figuras" / "07_indice_bienestar.png", dpi=200); plt.close(fig)
