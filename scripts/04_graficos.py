"""Paso 4: gráficos (PNG) para el README, el notebook y el video."""
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _estilo import plt, TXT, TXT2, GRID, CERO, COLOR, num, coma, titulos, fuente, margenes, valor_y_ic
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

RAIZ = Path(__file__).resolve().parents[1]
D, T = RAIZ / "datos", RAIZ / "tablas"
F = RAIZ / "figuras"; F.mkdir(exist_ok=True)


dist = pd.read_csv(D / "distritos_clasificados.csv", dtype={"ubigeo": str})
A = pd.read_csv(T / "promedios_por_grupo.csv")
B = pd.read_csv(T / "diferencias_ajustadas.csv")
GRIS = "#9e9e9e"          # grupos de referencia en barras y puntos
MAPA = {"Sin minería": "#f0f0f0", "Presencia menor": "#d0d0d0"}

# ---------- 1. Mapa ----------
geo = gpd.read_file(RAIZ / "insumos" / "limites" / "distritos.geojson").rename(columns={"IDDIST": "ubigeo"})
g = geo.merge(dist[["ubigeo", "grupo", "distrito"]], on="ubigeo", how="left")
g["grupo"] = g.grupo.fillna("Sin minería")
fig, ax = plt.subplots(figsize=(8, 10.5))
for k in ["Sin minería", "Presencia menor", "Solo informal", "Solo formal", "Formal + informal"]:
    g[g.grupo == k].plot(ax=ax, color=MAPA.get(k, COLOR[k]), edgecolor="white", linewidth=0.15)
ax.set_axis_off()
# lugares que se mencionan en el texto
geo_m = g.to_crs(32718)
def punto(mask):
    c = geo_m[mask].dissolve().centroid.to_crs(4326).iloc[0]
    return c.x, c.y
LUG = [("Madre de Dios\n(oro informal)", g.ubigeo.str.startswith("17"), (-68.6, -10.2), "left"),
       ("Pataz\n(oro informal)", g.ubigeo.str.startswith("1308"), (-75.3, -6.3), "right"),
       ("La Rinconada\n(Ananea)", g.distrito.eq("ANANEA"), (-68.4, -14.6), "left"),
       ("Las Bambas", g.ubigeo.eq("030506"), (-76.6, -13.4), "right"),
       ("Antamina", g.ubigeo.eq("021014"), (-79.3, -8.6), "right"),
       ("Cuajone y\nQuellaveco", g.ubigeo.eq("180106"), (-72.8, -18.5), "left")]
for txt, m, (tx, ty), ha in LUG:
    x, y = punto(m)
    ax.annotate(txt, (x, y), (tx, ty), ha=ha, va="center", fontsize=10, color=TXT,
                arrowprops=dict(arrowstyle="-", color="#555555", lw=0.8, shrinkA=2, shrinkB=2))
n = dist.grupo.value_counts()
ax.legend(handles=[Patch(facecolor=MAPA.get(k, COLOR[k]), edgecolor="#aaaaaa", linewidth=0.4, label=f"{k} ({n[k]})")
                   for k in ["Solo formal", "Solo informal", "Formal + informal", "Presencia menor", "Sin minería"]],
          loc="lower left", bbox_to_anchor=(0.0, 0.05), title="Distritos", title_fontsize=11.5, fontsize=11,
          alignment="left")
titulos(fig, "¿Dónde hay minería formal e informal?",
        "Formal: unidad de gran o mediana minería con producción en 2023-2024.\n"
        "Informal: 10 o más inscripciones de explotación en el REINFO.")
margenes(fig, 1.25, 0.45, izq=0.01, der=0.99)
fuente(fig, "Fuente: MINEM (producción 2023-2024), INGEMMET (REINFO, nov-2026), INEI. Límites: INEI.")
fig.savefig(F / "01_mapa_grupos.png"); plt.close(fig)

# ---------- 2. Validación: ¿la gente de estos distritos trabaja en minería? ----------
GR = ["Sin minería", "Presencia menor", "Solo informal", "Solo formal", "Formal + informal"]
v = A[A.variable == "trabaja_en_mineria"].set_index("grupo").loc[GR]
fig, ax = plt.subplots(figsize=(10, 5.6))
for y, k in enumerate(GR):
    r = v.loc[k]
    ax.barh(y, r.valor, color=COLOR[k] if k in ("Solo formal", "Solo informal", "Formal + informal") else GRIS, height=0.62)
    ax.hlines(y, r.ic_inf, r.ic_sup, color=TXT, lw=1.2)
    ax.text(r.ic_sup + 0.25, y, num(r.valor, 1) + " %", va="center", fontsize=11.5, color=TXT,
            fontweight="bold" if k == "Formal + informal" else "normal")
ax.set_yticks(range(len(GR)), GR)
ax.set_xlim(0, 20.5); coma(ax)
ax.set_xlabel("% de ocupados cuya actividad principal es minería (línea negra: intervalo de confianza 95 %)")
ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
titulos(fig, "¿Se trabaja en minería en estos distritos?",
        "Donde coexisten minería formal e informal, 1 de cada 8 ocupados trabaja en minería. En los distritos\n"
        "solo informales es apenas 1,6 %: muchos mineros del REINFO no se declaran como tales en la encuesta.")
margenes(fig, 1.35, 0.85, izq=0.17)
fuente(fig, "Fuente: INEI, ENAHO 2022-2024 (ocupados, CIIU rev. 4, divisiones 05-09).")
fig.savefig(F / "02_validacion_empleo_minero.png"); plt.close(fig)

# ---------- 3. Brecha simple vs. brecha comparando zonas parecidas ----------
IND = ["pobre", "secundaria_completa", "matriculado", "con_seguro", "atendido_en_establecimiento",
       "agua_red_publica", "desague_red_publica", "piso_de_tierra", "internet"]
CORTO = {"pobre": "Pobreza", "secundaria_completa": "Secundaria completa (25-64)", "matriculado": "Matrícula (12-16)",
         "con_seguro": "Seguro de salud", "atendido_en_establecimiento": "Atención en establecimiento",
         "agua_red_publica": "Agua por red pública", "desague_red_publica": "Desagüe por red pública",
         "piso_de_tierra": "Piso de tierra", "internet": "Internet"}
base = A[A.grupo == "Sin minería"].set_index("variable").valor
fig, axs = plt.subplots(1, 3, figsize=(15, 6.8), sharey=True)
ys = np.arange(len(IND))[::-1]
for ax, grp in zip(axs, ["Solo formal", "Solo informal", "Formal + informal"]):
    a = A[A.grupo == grp].set_index("variable")
    aj = B[(B.grupo == grp) & (B.ajuste == "zona y pobreza")].set_index("variable").loc[IND]
    cruda = [a.loc[v_, "valor"] - base[v_] for v_ in IND]
    for y in ys[::2]:
        ax.axhspan(y - 0.5, y + 0.5, color="#f7f7f7", zorder=0)
    ax.axvline(0, color=CERO, lw=1)
    for y, c_, d_ in zip(ys, cruda, aj.diferencia):          # flecha: de la brecha simple a la comparable
        ax.plot([c_, d_], [y, y], color="#cfcfcf", lw=1, zorder=1)
    ax.hlines(ys, aj.ic_inf.clip(-29.5), aj.ic_sup.clip(upper=24.5), color=COLOR[grp], lw=2.4, alpha=0.4, zorder=2)
    ax.scatter(cruda, ys, s=60, facecolor="white", edgecolor=TXT2, lw=1.4, zorder=3)
    sig = (aj.p_valor < 0.05).values
    ax.scatter(aj.diferencia, ys, s=80, color=COLOR[grp], edgecolor="white", lw=1.5, zorder=4)
    for y, d_, s_ in zip(ys, aj.diferencia, sig):
        if s_:
            ax.text(d_, y + 0.22, "*", ha="center", va="bottom", fontsize=15, fontweight="bold", color=TXT)
    ax.set_yticks(ys, [CORTO[v_] for v_ in IND])
    ax.set_title(grp, fontsize=13.5, color=COLOR[grp])
    ax.set_xlim(-30, 25); ax.set_ylim(-0.6, len(IND) - 0.4); coma(ax)
    ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    ax.set_xlabel("puntos porcentuales frente a distritos sin minería")
titulos(fig, "Las brechas grandes se achican al comparar zonas parecidas",
        "Zonas parecidas = misma área (urbano/rural), región natural, nivel de pobreza 2018 y año. "
        "Línea = intervalo de confianza 95 %; * = diferencia estadísticamente clara.")
fig.legend([Line2D([], [], marker="o", ls="", ms=8, mfc="white", mec=TXT2, mew=1.4),
            Line2D([], [], marker="o", ls="", ms=9, mfc="#555555", mec="white")],
           ["Diferencia simple", "Comparando zonas parecidas (color del grupo)"],
           loc="upper left", bbox_to_anchor=(0.005, 1 - 1.05 / 6.8), ncol=2, fontsize=11, handletextpad=0.3, columnspacing=1.5)
margenes(fig, 1.75, 0.95, izq=0.175, wspace=0.08)
fuente(fig, "Fuente: INEI, ENAHO 2022-2024 (101 790 hogares, 332 598 personas). Errores agrupados por distrito.")
fig.savefig(F / "03_brecha_simple_vs_ajustada.png"); plt.close(fig)

# ---------- 4. Pobreza 2018 de todos los distritos ----------
GR4 = ["Sin minería", "Presencia menor", "Solo formal", "Solo informal", "Formal + informal"]
fig, ax = plt.subplots(figsize=(11, 6.6))
rng = np.random.default_rng(1)
for i, k in enumerate(GR4):
    x = dist.loc[dist.grupo == k, "pobreza_2018"]
    c = COLOR[k] if k in ("Solo formal", "Solo informal", "Formal + informal") else GRIS
    ax.scatter(x, i + rng.uniform(-0.25, 0.25, len(x)), s=11, color=c, alpha=0.5, lw=0)
    med = x.median()
    ax.plot([med, med], [i - 0.36, i + 0.36], color=TXT, lw=2.6, solid_capstyle="round")
    ax.text(med + 0.8, i + 0.36, f"mediana {num(med)} %", ha="left", va="center", fontsize=11, color=TXT,
            fontweight="bold" if k == "Solo formal" else "normal")
ax.set_yticks(range(len(GR4)), [f"{k}\n{(dist.grupo == k).sum()} distritos" for k in GR4])
for lbl, k in zip(ax.get_yticklabels(), GR4):
    lbl.set_color(TXT)
ax.set_xlabel("Pobreza monetaria 2018 (% de la población, punto medio del intervalo del INEI)")
ax.set_xlim(0, 85); ax.grid(axis="x", color=GRID); ax.set_axisbelow(True); ax.set_ylim(-0.6, len(GR4) - 0.25)
titulos(fig, "Los distritos con solo minería formal tenían menos pobreza en 2018",
        "Cada punto es un distrito. Pero son solo 41, muy dispersos, y frente a distritos del mismo departamento la\n"
        "diferencia (−7,6 puntos) no es estadísticamente clara. Los distritos informales están en la mediana nacional.")
margenes(fig, 1.4, 0.85, izq=0.16)
fuente(fig, "Fuente: INEI, Mapa de Pobreza Monetaria Provincial y Distrital 2018; MINEM; INGEMMET.")
fig.savefig(F / "04_pobreza_todos_los_distritos.png"); plt.close(fig)

# ---------- 5. Por nivel económico ----------
N = pd.read_csv(T / "por_nivel_economico.csv")
NIV = ["Q1 más pobre", "Q2", "Q3", "Q4", "Q5 menos pobre"]
G5 = ["Sin minería", "Solo formal", "Solo informal", "Formal + informal"]
fig, axs = plt.subplots(1, 3, figsize=(15, 5.6))
for ax, var, tit in zip(axs, ["desague_red_publica", "secundaria_completa", "pobre"],
                        ["Desagüe por red pública (% de hogares)", "Secundaria completa, 25-64 años (%)",
                         "Pobreza monetaria 2022-2024 (%)"]):
    for k in G5:
        s = N[(N.variable == var) & (N.grupo == k)].set_index("nivel_economico").reindex(NIV)
        s.loc[~(s.distritos >= 5), "valor"] = np.nan  # celdas con menos de 5 distritos no se muestran
        ax.plot(range(5), s.valor.values, marker="o", ms=7, lw=2.2 if k != "Sin minería" else 3,
                color=COLOR[k], label=k, markeredgecolor="white", markeredgewidth=1.5,
                zorder=2 if k == "Sin minería" else 3, alpha=1 if k == "Sin minería" else 0.95)
    ax.set_xticks(range(5), ["Q1\nmás pobre", "Q2", "Q3", "Q4", "Q5\nmenos pobre"])
    ax.set_title(tit)
    ax.set_ylim(0, 100); ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    ax.tick_params(axis="y", colors=TXT2, labelsize=10.5)
    ax.spines["bottom"].set_color(GRID)
fig.legend(*axs[0].get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.005, 1 - 1.05 / 5.6),
           ncol=4, fontsize=11, handlelength=1.8)
titulos(fig, "Al mismo nivel económico, las diferencias son pequeñas o irregulares",
        "Nivel económico = quintil del distrito en el Mapa de Pobreza 2018. La línea gris gruesa es la referencia (sin minería). "
        "Se ocultan los puntos con menos de 5 distritos.")
margenes(fig, 1.85, 0.95, izq=0.04, wspace=0.18)
fuente(fig, "Fuente: INEI, ENAHO 2022-2024 y Mapa de Pobreza 2018; MINEM; INGEMMET.")
fig.savefig(F / "05_por_nivel_economico.png"); plt.close(fig)
print("ok")
