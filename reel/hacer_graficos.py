"""Gráficos de cada escena del reel (1000 x 760 px), hechos con las tablas del análisis.

Uso (desde la carpeta del repo):  python reel/hacer_graficos.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parents[1]
T, D, SAL = BASE / "tablas", BASE / "datos", BASE / "reel" / "recursos"
COLOR = {"Solo formal": "#257de0", "Solo informal": "#f47230", "Formal + informal": "#00b894",
         "Presencia menor": "#bdbdbd", "Sin minería": "#8a8a8a"}
TINTA, TINTA2, REJ = "#111111", "#555555", "#e3e3e3"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 22, "axes.edgecolor": REJ,
                     "axes.labelcolor": TINTA2, "xtick.color": TINTA2, "ytick.color": TINTA,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
                     "xtick.major.size": 0, "ytick.major.size": 0})
A = pd.read_csv(T / "promedios_por_grupo.csv")
B = pd.read_csv(T / "diferencias_ajustadas.csv")
dist = pd.read_csv(D / "distritos_clasificados.csv", dtype={"ubigeo": str})

def lienzo(titulo):
    fig, ax = plt.subplots(figsize=(10, 7.6), dpi=100)
    fig.suptitle(titulo, x=0.05, y=0.95, ha="left", fontsize=27, fontweight="bold", color=TINTA)
    return fig, ax

def guardar(fig, n, rect=(0.03, 0.03, 0.97, 0.86)):
    fig.tight_layout(rect=rect)
    fig.savefig(SAL / f"escena_{n}.png", dpi=100, facecolor="white"); plt.close(fig)

def nombre(g):
    return {"Formal + informal": "Ambas"}.get(g, g)

# 1 y 9: mapa
geo = gpd.read_file(BASE / "insumos" / "limites" / "distritos.geojson").rename(columns={"IDDIST": "ubigeo"})
g = geo.merge(dist[["ubigeo", "grupo"]], on="ubigeo", how="left").fillna({"grupo": "Sin minería"})
for n in (1, 9):
    fig, ax = plt.subplots(figsize=(10, 7.6), dpi=100)
    fondo = {"Sin minería": "#eeeeee", "Presencia menor": "#cfcfcf"}
    for k in ["Sin minería", "Presencia menor", "Solo informal", "Solo formal", "Formal + informal"]:
        g[g.grupo == k].plot(ax=ax, color=fondo.get(k, COLOR[k]), edgecolor="white", linewidth=0.1)
    ax.set_axis_off()
    for i, k in enumerate(["Solo formal", "Solo informal", "Formal + informal"]):
        ax.text(1.02, 0.62 - i * 0.12, "■", color=COLOR[k], transform=ax.transAxes, fontsize=30, va="center")
        ax.text(1.09, 0.62 - i * 0.12, nombre(k), transform=ax.transAxes, fontsize=24, va="center", color=TINTA)
    fig.subplots_adjust(left=0.0, right=0.68, top=0.98, bottom=0.02)
    fig.savefig(SAL / f"escena_{n}.png", dpi=100, facecolor="white"); plt.close(fig)

# 2: distritos por grupo
GR = ["Solo informal", "Formal + informal", "Solo formal"]
cnt = dist.grupo.value_counts()
fig, ax = lienzo("Distritos según su minería")
ax.barh([nombre(k) for k in GR][::-1], [cnt[k] for k in GR][::-1], color=[COLOR[k] for k in GR][::-1], height=0.6)
for y, k in enumerate(GR[::-1]):
    ax.text(cnt[k] + 4, y, str(cnt[k]), va="center", fontsize=28, fontweight="bold", color=TINTA)
ax.set_xticks([]); ax.set_xlim(0, 290)
ax.text(0, -0.13, "Además: 631 con presencia menor\ny 920 sin minería", transform=ax.transAxes, fontsize=20, color=TINTA2, va="top")
guardar(fig, 2, rect=(0.03, 0.06, 0.97, 0.86))

# 3: desagüe a primera vista
GR3 = ["Sin minería", "Solo formal", "Solo informal", "Formal + informal"]
v = A[A.variable == "desague_red_publica"].set_index("grupo").loc[GR3, "valor"]
fig, ax = lienzo("Hogares con desagüe por red pública (%)")
ax.bar([nombre(k).replace("Solo ", "Solo\n").replace("Sin ", "Sin\n") for k in GR3], v,
       color=[COLOR[k] for k in GR3], width=0.6)
for x, val in enumerate(v):
    ax.text(x, val + 1.5, f"{val:.0f} %", ha="center", fontsize=28, fontweight="bold", color=TINTA)
ax.set_yticks([]); ax.set_ylim(0, 92); ax.spines["bottom"].set_color(REJ)
guardar(fig, 3)

# 4: simple vs zonas parecidas, solo informal
IND = [("desague_red_publica", "Desagüe"), ("secundaria_completa", "Secundaria\ncompleta"), ("agua_red_publica", "Agua")]
base = A[A.grupo == "Sin minería"].set_index("variable").valor
a = A[A.grupo == "Solo informal"].set_index("variable").valor
b = B[(B.grupo == "Solo informal") & (B.ajuste == "zona y pobreza")].set_index("variable")
fig, ax = lienzo("Solo informal vs. sin minería (puntos)")
for y, (var, et) in enumerate(IND[::-1]):
    simple, aj = a[var] - base[var], b.loc[var, "diferencia"]
    ax.plot([simple, aj], [y, y], color="#cccccc", lw=4, zorder=1)
    ax.scatter(simple, y, s=420, facecolor="white", edgecolor=TINTA2, lw=3, zorder=3)
    ax.scatter(aj, y, s=420, color=COLOR["Solo informal"], zorder=4)
    if abs(simple - aj) > 1.2:
        ax.text(simple, y + 0.28, f"{simple:+.0f}", ha="center", fontsize=22, color=TINTA2)
    ax.text(aj, y + 0.28, f"{aj:+.0f}", ha="center", fontsize=22, color=TINTA, fontweight="bold")
ax.set_yticks(range(len(IND)), [e for _, e in IND[::-1]])
ax.axvline(0, color="#999999", lw=1.5); ax.set_xlim(-12, 3); ax.set_ylim(-0.6, 2.7)
ax.grid(axis="x", color=REJ)
ax.text(0, -0.14, "○ a primera vista     ● comparando zonas parecidas", transform=ax.transAxes, fontsize=20, color=TINTA2)
guardar(fig, 4, rect=(0.03, 0.06, 0.97, 0.86))

# 5: pobreza 2018 medianas
GR5 = ["Sin minería", "Solo formal", "Solo informal", "Formal + informal"]
med = dist.groupby("grupo").pobreza_2018.median().loc[GR5]
fig, ax = lienzo("Pobreza 2018 del distrito típico (%)")
ax.bar([nombre(k).replace("Solo ", "Solo\n").replace("Sin ", "Sin\n") for k in GR5], med,
       color=[COLOR[k] for k in GR5], width=0.6)
for x, val in enumerate(med):
    ax.text(x, val + 1, f"{val:.0f} %", ha="center", fontsize=28, fontweight="bold", color=TINTA)
ax.set_yticks([]); ax.set_ylim(0, 45)
guardar(fig, 5)

# 6: casos emblemáticos, sin Lima ni las ciudades de Cajamarca y Puerto Maldonado
from matplotlib.patches import Patch
C6 = pd.read_csv(T / "casos_emblematicos_sin_ciudades.csv").set_index("variable")
IND6 = [("con_seguro", "Seguro\nde salud"), ("essalud", "Empleo\nformal"),
        ("atendido_en_establecimiento", "Atención\nmédica"), ("pobre", "Pobreza")]
fig, ax = lienzo("Frente a zonas parecidas (puntos)")
xs = np.arange(len(IND6))
for off, c, col in [(-0.2, "Gran minería", COLOR["Solo formal"]), (0.2, "Oro informal", COLOR["Solo informal"])]:
    for x, (v_, _) in zip(xs, IND6):
        d, sig = C6.loc[v_, f"dif_zona_{c}"], C6.loc[v_, f"p_zona_{c}"] < 0.05
        ax.bar(x + off, d, width=0.38, color=col, alpha=1 if sig else 0.35)
        ax.text(x + off, min(d, 0) - 0.4, (f"{d:+.0f}" if round(d) else "0") + ("*" if sig else ""),
                ha="center", va="top", fontsize=22, fontweight="bold" if sig else "normal",
                color=TINTA if sig else TINTA2)
ax.axhline(0, color="#888888", lw=1.5)
ax.set_xticks(xs, [e for _, e in IND6], fontsize=20); ax.tick_params(axis="x", pad=8)
ax.xaxis.set_ticks_position("top"); ax.set_yticks([]); ax.set_ylim(-14.5, 0.5)
for sp in ax.spines.values(): sp.set_visible(False)
ax.legend(handles=[Patch(color=COLOR["Solo formal"], label="Gran minería"),
                   Patch(color=COLOR["Solo informal"], label="Oro informal")],
          loc="lower right", frameon=False, fontsize=22)
fig.text(0.05, 0.03, "* = diferencia clara. Sin Lima, Cajamarca ciudad ni Puerto Maldonado.", fontsize=16, color=TINTA2)
fig.subplots_adjust(top=0.72, bottom=0.1, left=0.04, right=0.98)
fig.savefig(SAL / "escena_6.png", dpi=100, facecolor="white"); plt.close(fig)

# 7: IDH del PNUD 2024, frente a distritos sin minería del mismo departamento
I = pd.read_csv(T / "idh_por_grupo.csv")
I = I[(I.anio == 2024) & (I.variable == "idh")].set_index("grupo")
F7 = [("Solo formal", "Solo formal", COLOR["Solo formal"]), ("Gran minería", "Gran minería\n(9 sedes)", COLOR["Solo formal"]),
      ("Oro informal", "Oro informal\n(29 distritos)", COLOR["Solo informal"])]
fig, ax = lienzo("Desarrollo humano (IDH, PNUD 2024)")
for y, (k, et, col) in enumerate(F7[::-1]):
    d, sig = I.loc[k, "dif_mismo_departamento"] * 100, I.loc[k, "p_valor"] < 0.05
    ax.barh(y, d, height=0.55, color=col, alpha=1 if sig else 0.35)
    txt = (f"{d:+.0f}" if round(d) else "0") + (" *" if sig else "")
    ax.text(d + (0.4 if d >= 0 else -0.4), y, txt, va="center", ha="left" if d >= 0 else "right",
            fontsize=30, fontweight="bold" if sig else "normal", color=TINTA if sig else TINTA2)
ax.set_yticks(range(3), [et for _, et, _ in F7[::-1]], fontsize=22)
ax.axvline(0, color="#888888", lw=1.5); ax.set_xticks([]); ax.set_xlim(-9, 10)
for sp in ax.spines.values(): sp.set_visible(False)
fig.text(0.05, 0.84, "Puntos frente a distritos sin minería del mismo departamento", fontsize=19, color=TINTA2)
fig.text(0.05, 0.03, "* = diferencia clara. IDH × 100. Sin Lima ni Callao.", fontsize=16, color=TINTA2)
fig.subplots_adjust(top=0.78, bottom=0.1, left=0.3, right=0.97)
fig.savefig(SAL / "escena_7.png", dpi=100, facecolor="white"); plt.close(fig)

# 8: derechos laborales, mineros sin pensión
L = pd.read_csv(T / "derechos_laborales.csv")
L = L[(L.comparacion == "casos") & (L.variable == "minero_sin_pension")].set_index("grupo")
F8 = [("Sin minería", "Sin minería", "#8a8a8a"), ("Gran minería", "Gran minería", COLOR["Solo formal"]),
      ("Oro informal", "Oro informal", COLOR["Solo informal"])]
fig, ax = lienzo("Mineros sin pensión (AFP u ONP)")
for x, (k, et, col) in enumerate(F8):
    v = L.loc[k, "promedio"]
    ax.bar(x, v, width=0.6, color=col)
    ax.text(x, v + 2, f"{v:.0f} %", ha="center", fontsize=34, fontweight="bold", color=TINTA)
ax.set_xticks(range(3), [et for _, et, _ in F8], fontsize=24); ax.set_yticks([]); ax.set_ylim(0, 105)
for sp in ax.spines.values(): sp.set_visible(False)
fig.text(0.05, 0.84, "Ocupados en minería, ENAHO 2022-2024", fontsize=19, color=TINTA2)
fig.subplots_adjust(top=0.78, bottom=0.1, left=0.04, right=0.96)
fig.savefig(SAL / "escena_8.png", dpi=100, facecolor="white"); plt.close(fig)
print("ok")
