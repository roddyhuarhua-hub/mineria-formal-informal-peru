"""Paso 4: gráficos (PNG) para el README, el notebook y el video."""
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

RAIZ = Path(__file__).resolve().parents[1]
D, T = RAIZ / "datos", RAIZ / "tablas"
F = RAIZ / "figuras"; F.mkdir(exist_ok=True)

TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
COLOR = {"Solo formal": "#257de0", "Solo informal": "#f47230", "Formal + informal": "#00b894",
         "Presencia menor": "#bdbdbd", "Sin minería": "#ededed"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": TXT,
                     "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT2,
                     "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "axes.facecolor": "white", "savefig.dpi": 200})
FUENTE = "Fuente: MINEM (producción 2023-2024), INGEMMET (REINFO, nov-2026), INEI (ENAHO 2022-2024, Mapa de Pobreza 2018)."

def pie(fig, texto=FUENTE):
    fig.text(0.01, 0.01, texto, fontsize=8, color=TXT2, ha="left", va="bottom")

dist = pd.read_csv(D / "distritos_clasificados.csv", dtype={"ubigeo": str})
A = pd.read_csv(T / "promedios_por_grupo.csv")
B = pd.read_csv(T / "diferencias_ajustadas.csv")

# ---------- 1. Mapa ----------
geo = gpd.read_file(RAIZ / "insumos" / "limites" / "distritos.geojson").rename(columns={"IDDIST": "ubigeo"})
g = geo.merge(dist[["ubigeo", "grupo"]], on="ubigeo", how="left")
g["grupo"] = g.grupo.fillna("Sin minería")
fig, ax = plt.subplots(figsize=(7.5, 10))
for k in ["Sin minería", "Presencia menor", "Solo informal", "Solo formal", "Formal + informal"]:
    g[g.grupo == k].plot(ax=ax, color=COLOR[k], edgecolor="white", linewidth=0.15)
ax.set_axis_off()
n = dist.grupo.value_counts()
ax.legend(handles=[Patch(facecolor=COLOR[k], edgecolor="#999999", linewidth=0.4, label=f"{k} ({n[k]})")
                   for k in ["Solo formal", "Solo informal", "Formal + informal", "Presencia menor", "Sin minería"]],
          loc="lower left", frameon=False, title="Distritos", title_fontsize=11, fontsize=10)
ax.set_title("¿Dónde hay minería formal e informal?", loc="left", fontsize=16, fontweight="bold")
ax.text(0, 1.0, "Formal: unidad de gran o mediana minería con producción en 2023-2024.\n"
        "Informal: 10 o más inscripciones de explotación en el REINFO.", transform=ax.transAxes,
        fontsize=9.5, color=TXT2, va="top")
pie(fig); fig.savefig(F / "01_mapa_grupos.png", bbox_inches="tight"); plt.close(fig)

# ---------- 2. Validación: ¿la gente de estos distritos trabaja en minería? ----------
GR = ["Sin minería", "Presencia menor", "Solo informal", "Solo formal", "Formal + informal"]
v = A[A.variable == "trabaja_en_mineria"].set_index("grupo").loc[GR]
fig, ax = plt.subplots(figsize=(9, 4.6))
ax.barh(GR, v.valor, color=[COLOR[k] if k not in ("Sin minería", "Presencia menor") else "#9e9e9e" for k in GR],
        height=0.6)
ax.errorbar(v.valor, GR, xerr=[v.valor - v.ic_inf, v.ic_sup - v.valor], fmt="none", ecolor=TXT2, capsize=3, lw=1)
for y, (val, sup) in enumerate(zip(v.valor, v.ic_sup)):
    ax.text(sup + 0.3, y, f"{val:.1f} %".replace(".", ","), va="center", fontsize=10, color=TXT)
ax.set_xlabel("% de ocupados cuya actividad principal es minería")
ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
fig.set_size_inches(9, 5.4)
fig.suptitle("¿Se trabaja en minería en estos distritos?", x=0.01, y=0.985, ha="left", fontsize=14, fontweight="bold")
fig.text(0.01, 0.925, "Donde coexisten minería formal e informal, 1 de cada 8 ocupados trabaja en minería.\n"
         "En los distritos solo informales es apenas 1,6 %: muchos mineros REINFO no aparecen como tales en la encuesta.",
         fontsize=10, color=TXT2, va="top")
fig.subplots_adjust(top=0.80, bottom=0.17, left=0.2, right=0.97)
pie(fig, "Fuente: INEI, ENAHO 2022-2024 (ocupados, CIIU rev.4 divisiones 05-09). Barras: intervalo de confianza 95 %.")
fig.savefig(F / "02_validacion_empleo_minero.png", bbox_inches="tight"); plt.close(fig)

# ---------- 3. Brecha simple vs. brecha comparando zonas parecidas ----------
IND = ["pobre", "secundaria_completa", "matriculado", "con_seguro", "atendido_en_establecimiento",
       "agua_red_publica", "desague_red_publica", "piso_de_tierra", "internet"]
CORTO = {"pobre": "Pobreza", "secundaria_completa": "Secundaria completa (25-64)", "matriculado": "Matrícula (12-16)",
         "con_seguro": "Seguro de salud", "atendido_en_establecimiento": "Atención en establecimiento",
         "agua_red_publica": "Agua red pública", "desague_red_publica": "Desagüe red pública",
         "piso_de_tierra": "Piso de tierra", "internet": "Internet"}
base = A[A.grupo == "Sin minería"].set_index("variable").valor
fig, axs = plt.subplots(1, 3, figsize=(15, 6.2), sharey=True)
for ax, grp in zip(axs, ["Solo formal", "Solo informal", "Formal + informal"]):
    a = A[A.grupo == grp].set_index("variable")
    b = B[(B.grupo == grp) & (B.ajuste == "zona y pobreza")].set_index("variable")
    ys = np.arange(len(IND))[::-1]
    cruda = [a.loc[v_, "valor"] - base[v_] for v_ in IND]
    aj = b.loc[IND]
    ax.axvline(0, color="#999999", lw=1)
    ax.hlines(ys, aj.ic_inf, aj.ic_sup, color=COLOR[grp], lw=2.2, alpha=0.55)
    ax.scatter(cruda, ys, s=60, facecolor="white", edgecolor=TXT2, lw=1.4, zorder=3, label="Diferencia simple")
    sig = aj.p_valor < 0.05
    ax.scatter(aj.diferencia, ys, s=70, color=COLOR[grp], edgecolor="white", lw=1.5, zorder=4,
               label="Comparando zonas parecidas")
    for y, d_, s_ in zip(ys, aj.diferencia, sig):
        if s_:
            ax.text(d_, y + 0.28, "*", ha="center", fontsize=14, color=TXT)
    ax.set_yticks(ys, [CORTO[v_] for v_ in IND])
    ax.set_title(grp, loc="left", fontsize=13, fontweight="bold")
    ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    ax.set_xlabel("puntos porcentuales vs. distritos sin minería")
    ax.set_xlim(-25, 25)
from matplotlib.lines import Line2D
h_ = [Line2D([], [], marker="o", ls="", ms=8, mfc="white", mec=TXT2, mew=1.4),
      Line2D([], [], marker="o", ls="", ms=8, mfc="#555555", mec="white")]
l_ = ["Diferencia simple", "Comparando zonas parecidas (color del grupo)"]
fig.legend(h_, l_, loc="upper right", bbox_to_anchor=(0.99, 0.985), frameon=False, fontsize=10, ncol=2)
fig.suptitle("Las brechas grandes se achican al comparar zonas parecidas", x=0.01, ha="left", fontsize=16, fontweight="bold")
fig.text(0.01, 0.905, "Zonas parecidas = misma área (urbano/rural), región natural, nivel de pobreza 2018 y año. "
         "La línea es el intervalo de confianza 95 %; * = diferencia estadísticamente clara.", fontsize=10, color=TXT2)
fig.tight_layout(rect=(0, 0.04, 1, 0.89))
pie(fig, "Fuente: INEI, ENAHO 2022-2024 (101 790 hogares, 332 598 personas). Errores agrupados por distrito.")
fig.savefig(F / "03_brecha_simple_vs_ajustada.png", bbox_inches="tight"); plt.close(fig)

# ---------- 4. Pobreza 2018 de todos los distritos ----------
GR4 = ["Sin minería", "Presencia menor", "Solo formal", "Solo informal", "Formal + informal"]
fig, ax = plt.subplots(figsize=(10, 6.2))
rng = np.random.default_rng(1)
for i, k in enumerate(GR4):
    x = dist.loc[dist.grupo == k, "pobreza_2018"]
    c = COLOR[k] if k not in ("Sin minería", "Presencia menor") else "#9e9e9e"
    ax.scatter(x, i + rng.uniform(-0.22, 0.22, len(x)), s=9, color=c, alpha=0.45, lw=0)
    med = x.median()
    ax.plot([med, med], [i - 0.32, i + 0.32], color=TXT, lw=2.2)
    ax.text(med, i + 0.38, f"mediana {med:.0f} %", ha="center", va="bottom", fontsize=9, color=TXT)
ax.set_yticks(range(len(GR4)), [f"{k}\n({(dist.grupo == k).sum()} distritos)" for k in GR4])
ax.set_xlabel("Pobreza monetaria 2018 (% de la población, punto medio del intervalo INEI)")
ax.grid(axis="x", color=GRID); ax.set_axisbelow(True); ax.set_ylim(-0.6, len(GR4) - 0.2)
fig.suptitle("Los distritos con solo minería formal tenían menos pobreza en 2018", x=0.01, ha="left", y=0.985,
             fontsize=14, fontweight="bold")
fig.text(0.01, 0.95, "Cada punto es un distrito. Pero son solo 41, muy dispersos, y frente a distritos del mismo departamento\n"
         "la diferencia (-7,6 puntos) no es estadísticamente clara. Los informales están en la mediana nacional.",
         fontsize=10, color=TXT2, va="top")
fig.subplots_adjust(bottom=0.15, top=0.84, left=0.17, right=0.98)
pie(fig, "Fuente: INEI, Mapa de Pobreza Monetaria Provincial y Distrital 2018; MINEM; INGEMMET.")
fig.savefig(F / "04_pobreza_todos_los_distritos.png", bbox_inches="tight"); plt.close(fig)

# ---------- 5. Por nivel económico ----------
N = pd.read_csv(T / "por_nivel_economico.csv")
NIV = ["Q1 más pobre", "Q2", "Q3", "Q4", "Q5 menos pobre"]
fig, axs = plt.subplots(1, 3, figsize=(15, 4.8), sharey=False)
for ax, var, tit in zip(axs, ["desague_red_publica", "secundaria_completa", "pobre"],
                        ["Desagüe por red pública (% hogares)", "Secundaria completa, 25-64 años (%)",
                         "Pobreza monetaria 2022-2024 (%)"]):
    for k in ["Sin minería", "Solo formal", "Solo informal", "Formal + informal"]:
        s = N[(N.variable == var) & (N.grupo == k)].set_index("nivel_economico").reindex(NIV)
        s.loc[~(s.distritos >= 5), "valor"] = np.nan  # celdas con menos de 5 distritos no se muestran
        c = COLOR[k] if k != "Sin minería" else "#7a7a7a"
        ax.plot(range(5), s.valor.values, marker="o", ms=7, lw=2, color=c, label=k,
                markeredgecolor="white", markeredgewidth=1.5)
    ax.set_xticks(range(5), ["Q1\nmás pobre", "Q2", "Q3", "Q4", "Q5\nmenos pobre"])
    ax.set_title(tit, loc="left", fontsize=12, fontweight="bold")
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
axs[0].legend(frameon=False, fontsize=9, loc="lower right")
fig.suptitle("Al mismo nivel económico, las diferencias son pequeñas o irregulares", x=0.01, ha="left", fontsize=16, fontweight="bold")
fig.text(0.01, 0.885, "Nivel económico = quintil del distrito en el Mapa de Pobreza 2018. Se ocultan los puntos con menos de 5 distritos.",
         fontsize=10, color=TXT2)
fig.tight_layout(rect=(0, 0.04, 1, 0.87))
pie(fig, "Fuente: INEI, ENAHO 2022-2024 y Mapa de Pobreza 2018; MINEM; INGEMMET.")
fig.savefig(F / "05_por_nivel_economico.png", bbox_inches="tight"); plt.close(fig)
print("ok")
