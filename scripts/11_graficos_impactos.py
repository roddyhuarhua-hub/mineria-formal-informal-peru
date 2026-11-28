"""Paso 11: gráficos de impactos laborales (09) y de impactos en el territorio (10)."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _estilo import plt, TXT, TXT2, GRID, CERO, COLOR, num, coma, titulos, fuente, margenes
from matplotlib.patches import Patch

RAIZ = Path(__file__).resolve().parents[1]
T, F, D = RAIZ / "tablas", RAIZ / "figuras", RAIZ / "datos"

# ---------- 09. Derechos laborales: gran minería vs. oro informal ----------
L = pd.read_csv(T / "derechos_laborales.csv")
L = L[L.comparacion == "casos"].set_index(["variable", "grupo"])
V = [("minero_sin_pension", "Mineros sin pensión"), ("minero_informal", "Mineros con\nempleo informal"),
     ("empleo_informal", "Empleo informal\n(todos los ocupados)"), ("sin_contrato", "Asalariados\nsin contrato"),
     ("sin_pension", "Sin pensión\n(todos los ocupados)"), ("jornada_mas_48", "Jornada de más\nde 48 horas"),
     ("trabajo_adolescente", "Adolescentes de\n14 a 17 que trabajan")]
fig, ax = plt.subplots(figsize=(12, 8.8))
ys = np.arange(len(V))[::-1] * 1.0
for y in ys[::2]:
    ax.axhspan(y - 0.5, y + 0.5, color="#f7f7f7", zorder=0)
for off, c in [(0.18, "Gran minería"), (-0.18, "Oro informal")]:
    for y, (v, _) in zip(ys + off, V):
        r = L.loc[(v, c)]
        d, sig = r.diferencia, r.p_valor < 0.05
        ax.barh(y, d, height=0.32, color=COLOR[c], alpha=1 if sig else 0.35)
        ax.text(d + (1 if d >= 0 else -1), y, num(d, 0, True) + (" *" if sig else ""), va="center",
                ha="left" if d >= 0 else "right", fontsize=12, color=TXT if sig else TXT2,
                fontweight="bold" if sig else "normal")
        # nivel del grupo, al borde derecho
        ax.text(1.005, y, f"{num(r.promedio)} %", transform=ax.get_yaxis_transform(), va="center", ha="left",
                fontsize=10.5, color=TXT2)
ax.text(1.005, len(V) - 0.35, "nivel", transform=ax.get_yaxis_transform(), ha="left", fontsize=10, color=TXT2,
        fontweight="bold")
ax.axvline(0, color=CERO, lw=1.2)
ax.set_yticks(ys, [e for _, e in V]); ax.set_xlim(-30, 72); ax.set_ylim(-0.55, len(V) - 0.45); coma(ax)
ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
ax.set_xlabel("puntos porcentuales frente a zonas parecidas sin minería")
titulos(fig, "Trabajar en el oro informal: sin pensión, sin contrato, jornadas largas",
        "Nueve de cada diez mineros de las zonas de oro informal no aportan a una pensión, frente a menos de uno de cada diez\n"
        "en los distritos de gran minería. Barras sólidas y * = diferencia estadísticamente clara; tenues = no concluyente.")
fig.legend(handles=[Patch(color=COLOR["Gran minería"], label="Gran minería: 9 distritos sede"),
                    Patch(color=COLOR["Oro informal"], label="Oro informal: 20 distritos")],
           loc="upper left", bbox_to_anchor=(0.005, 1 - 1.5 / 8.8), ncol=2, fontsize=11.5)
margenes(fig, 2.0, 1.15, izq=0.19, der=0.9)
fuente(fig, "Ocupados de 14 años a más. Empleo informal: variable oficial del INEI (solo 2022-2023; no se publicó en 2024). "
       "Mineros: ocupados cuya actividad principal es minería\n(49 en gran minería y 143 en oro informal con dato de informalidad). "
       "Sin Lima, Callao ni las ciudades de Cajamarca y Puerto Maldonado. Fuente: INEI, ENAHO 2022-2024.")
fig.savefig(F / "09_derechos_laborales.png"); plt.close(fig)

# ---------- 10. Impactos en el territorio ----------
R = pd.read_csv(T / "impactos_territorio.csv")
terr = pd.read_csv(D / "territorio.csv", dtype={"ubigeo": str})
FIL = [("grupos", "Sin minería", "Sin minería"), ("grupos", "Solo formal", "Solo formal"),
       ("grupos", "Solo informal", "Solo informal"), ("grupos", "Formal + informal", "Formal + informal"),
       ("casos", "Gran minería", "Gran minería (9 sedes)"), ("casos", "Oro informal", "Oro informal (29)")]
PAN = [("conflicto_minero", "Conflicto minero registrado\npor la Defensoría, 2015-2026"),
       ("con_pasivos", "Pasivos ambientales\nmineros (OEFA 2025)"),
       ("con_denuncia_minera", "Denuncia ambiental contra\nla minería (SINADA 2019-2025)")]
fig, axs = plt.subplots(1, 3, figsize=(15, 6.4), sharey=True)
ys = np.array([7.0, 6.0, 5.0, 4.0, 1.9, 0.9])
for ax, (v, tit) in zip(axs, PAN):
    ax.axhspan(3.4, 7.6, color="#f7f7f7", zorder=0)
    for y, (comp, g, _) in zip(ys, FIL):
        r = R[(R.comparacion == comp) & (R.grupo == g) & (R.variable == v)].iloc[0]
        sig = (r.p_valor < 0.05) if g != "Sin minería" else True
        ax.barh(y, r.promedio, height=0.62, color=COLOR[g], alpha=1 if sig else 0.4)
        ax.text(r.promedio + 1.5, y, f"{num(r.promedio)} %" + (" *" if g != "Sin minería" and sig else ""),
                va="center", fontsize=11.5, color=TXT, fontweight="bold" if g != "Sin minería" and sig else "normal")
    ax.set_title(tit, fontsize=12.5)
    ax.set_xlim(0, 118); ax.set_xticks([0, 25, 50, 75, 100]); coma(ax)
    ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    ax.text(0.5, -0.1, "% de distritos", transform=ax.transAxes, ha="center", fontsize=10, color=TXT2)
axs[0].set_yticks(ys, [n for _, _, n in FIL]); axs[0].set_ylim(0.3, 7.95)
axs[0].text(-0.02, 7.55, "GRUPOS DE DISTRITOS", transform=axs[0].get_yaxis_transform(), ha="right", va="bottom",
            fontsize=9.5, color=TXT2, fontweight="bold")
axs[0].text(-0.02, 2.45, "CASOS EMBLEMÁTICOS", transform=axs[0].get_yaxis_transform(), ha="right", va="bottom",
            fontsize=9.5, color=TXT2, fontweight="bold")
titulos(fig, "Donde hay gran minería hay conflicto y denuncia; en el oro informal, casi no se registra",
        "Porcentaje de distritos de cada grupo. * = diferente de los distritos sin minería del mismo departamento. Que el oro "
        "informal registre menos\nconflictos y denuncias no prueba menos daño: sin una empresa formal ni un Estado presente, "
        "hay menos a quién reclamar.")
margenes(fig, 2.0, 1.0, izq=0.14, der=0.99, wspace=0.08)
fuente(fig, "Sin Lima ni Callao; casos emblemáticos sin las ciudades de Cajamarca y Puerto Maldonado. Conflictos: solo casos ubicados "
       "a nivel de distrito. Fuentes: Defensoría del Pueblo (reportes mensuales),\nOEFA (pasivos ambientales mineros 2025; "
       "denuncias SINADA 2019 - feb. 2025); MINEM; INGEMMET.")
fig.savefig(F / "10_impactos_territorio.png"); plt.close(fig)
print("ok")
