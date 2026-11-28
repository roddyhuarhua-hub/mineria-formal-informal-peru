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
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _estilo import plt, TXT, TXT2, GRID, CERO, COLOR, num, coma, titulos, fuente, margenes, valor_y_ic
FIL = [("grupos", "Solo formal", "Solo formal (41 distritos)"), ("grupos", "Solo informal", "Solo informal (235)"),
       ("grupos", "Formal + informal", "Formal + informal (47)"),
       ("casos", "Gran minería", "Gran minería (9 sedes)"), ("casos", "Oro informal", "Oro informal (29 distritos)")]
r24 = R[R.anio == 2024]
fig, axs = plt.subplots(1, 4, figsize=(16, 6.4), sharey=True)
ys = np.array([5.6, 4.6, 3.6, 1.6, 0.6])
PAN = [("idh", "IDH", "puntos (0 a 100)", 100, (-10, 18), [-10, -5, 0, 5, 10], 0),
       ("esperanza_vida", "Esperanza de vida", "años", 1, (-3, 2.6), [-3, -2, -1, 0, 1, 2], 1),
       ("anios_educacion", "Años de educación", "años", 1, (-2.5, 3.6), [-2, -1, 0, 1, 2], 1),
       ("ingreso_pc", "Ingreso por persona", "soles al mes", 1, (-250, 420), [-200, -100, 0, 100, 200], 0)]
for ax, (v, etq, unidad, k, xl, xt, dec) in zip(axs, PAN):
    ax.axhspan(2.1, 6.55, color="#f7f7f7", zorder=0)
    ax.axvline(0, color=CERO, lw=1)
    for y, (comp, g, _) in zip(ys, FIL):
        r = r24[(r24.comparacion == comp) & (r24.variable == v) & (r24.grupo == g)].iloc[0]
        dd, lo, hi = r.dif_mismo_departamento * k, r.ic_inf * k, r.ic_sup * k
        valor_y_ic(ax, y, dd, lo, hi, COLOR[g], r.p_valor < 0.05, num(dd, dec, True), (xl[1] - xl[0]) * 0.02)
    ax.set_title(etq, fontsize=13 if v == "idh" else 12.5)
    ax.set_xlim(*xl); ax.set_xticks(xt); coma(ax); ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    ax.text(0.5, -0.11, unidad, transform=ax.transAxes, ha="center", fontsize=10, color=TXT2)
axs[0].set_yticks(ys, [n for _, _, n in FIL]); axs[0].set_ylim(0, 6.55)
axs[0].text(-0.02, 6.12, "GRUPOS DE DISTRITOS", transform=axs[0].get_yaxis_transform(), ha="right", va="bottom",
            fontsize=9.5, color=TXT2, fontweight="bold")
axs[0].text(-0.02, 2.12, "CASOS EMBLEMÁTICOS", transform=axs[0].get_yaxis_transform(), ha="right", va="bottom",
            fontsize=9.5, color=TXT2, fontweight="bold")
titulos(fig, "Índice de Desarrollo Humano oficial (PNUD 2024): el oro informal se queda atrás",
        "Diferencia frente a distritos sin minería del mismo departamento, ponderada por población. Cubre todos los distritos "
        "(no es una\nencuesta), pero es una estimación modelada del PNUD. Línea = intervalo 95 %; * = diferencia clara.")
margenes(fig, 1.6, 1.0, izq=0.14, der=0.99, wspace=0.1)
fuente(fig, "Sin Lima Metropolitana ni Callao; los casos emblemáticos, sin las ciudades de Cajamarca y Puerto Maldonado. "
       "Fuente: PNUD Perú, Informe sobre Desarrollo Humano 2025, Anexo 1 (IDH distrital 2017-2024); MINEM; INGEMMET.")
fig.savefig(RAIZ / "figuras" / "08_idh_pnud.png"); plt.close(fig)
