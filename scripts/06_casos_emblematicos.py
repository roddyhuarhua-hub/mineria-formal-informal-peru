"""Paso 6: casos emblemáticos, sin Lima Metropolitana ni Callao.

GRAN MINERÍA: distritos donde operan las grandes minas de cobre y oro (según MINEM 2023-2024):
  Las Bambas (Challhuahuacho), Constancia (Velille, Chumbivilcas), Cuajone y Quellaveco (Torata),
  Toquepala (Ilabaya), Yanacocha (Cajamarca y La Encañada), Cerro Corona (Hualgayoc),
  Antamina (San Marcos), Antapaccay (Espinar), Cerro Verde (Yarabamba).
ORO INFORMAL: distritos con 10 o más inscripciones REINFO en Madre de Dios, la provincia de Pataz
  y las provincias de Sandia, Carabaya y San Antonio de Putina (La Rinconada, Puno).
Se comparan con los distritos SIN MINERÍA del resto del país (sin Lima Metropolitana ni Callao).
Salida: tablas/casos_*.csv y figuras/06_casos_emblematicos.png
"""
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

RAIZ = Path(__file__).resolve().parents[1]
D, T = RAIZ / "datos", RAIZ / "tablas"
dist = pd.read_csv(D / "distritos_clasificados.csv", dtype={"ubigeo": str})

GRAN = {"030506": "Challhuahuacho (Las Bambas)", "080708": "Velille (Constancia)",
        "180106": "Torata (Cuajone, Quellaveco)", "230302": "Ilabaya (Toquepala)",
        "060101": "Cajamarca (Yanacocha)", "060105": "La Encañada (Yanacocha)",
        "060703": "Hualgayoc (Cerro Corona)", "021014": "San Marcos (Antamina)",
        "080801": "Espinar (Antapaccay)", "040127": "Yarabamba (Cerro Verde)"}
oro = dist[(dist.reinfo_explotacion >= 10) & (
    (dist.departamento == "MADRE DE DIOS") |
    ((dist.departamento == "LA LIBERTAD") & (dist.provincia == "PATAZ")) |
    ((dist.departamento == "PUNO") & dist.provincia.isin(["SANDIA", "CARABAYA", "SAN ANTONIO DE PUTINA"])))]
ORO = dict(zip(oro.ubigeo, oro.distrito.str.title() + " (" + oro.provincia.str.title() + ")"))

# comprobar que los ubigeos de GRAN son los distritos correctos
chk = dist.set_index("ubigeo").loc[list(GRAN), ["departamento", "distrito", "unidades_gran_mediana"]]
assert (chk.unidades_gran_mediana > 0).all(), chk
print(chk.to_string())

caso = {**{u: "Gran minería" for u in GRAN}, **{u: "Oro informal" for u in ORO}}
sinmin = set(dist.loc[dist.grupo == "Sin minería", "ubigeo"])

h = pd.read_csv(D / "hogares.csv.gz", dtype={"ubigeo": str})
p = pd.read_csv(D / "personas.csv.gz", dtype={"ubigeo": str})

CIUDADES = {"060101": "Cajamarca", "170101": "Tambopata (Puerto Maldonado)"}

def marcar(df, sin_ciudades=False):
    df = df[df.region != "Lima Metropolitana"].copy()
    df["caso"] = df.ubigeo.map(caso)
    df.loc[df.ubigeo.isin(sinmin), "caso"] = "Sin minería"
    if sin_ciudades:  # las dos capitales regionales pesan mucho en la muestra
        df = df[~df.ubigeo.isin(CIUDADES)]
    return df.dropna(subset=["caso"])

IND = [("pobre", "Pobreza monetaria (%)", h, None, "peso"),
       ("gasto_vs_linea", "Gasto por persona / línea de pobreza", h, None, "peso"),
       ("trabaja_en_mineria", "Ocupados en minería (%)", p, None, "facpob07"),
       ("essalud", "EsSalud, señal de empleo formal (%)", p, None, "facpob07"),
       ("anios_educacion", "Años de estudio (25-64)", p, "edad.between(25, 64)", "facpob07"),
       ("secundaria_completa", "Secundaria completa (25-64, %)", p, "edad.between(25, 64)", "facpob07"),
       ("matriculado", "Matrícula 12-16 años (%)", p, "edad.between(12, 16)", "facpob07"),
       ("con_seguro", "Con seguro de salud (%)", p, None, "facpob07"),
       ("atendido_en_establecimiento", "Se atendió en establecimiento al enfermar (%)", p, None, "facpob07"),
       ("agua_red_publica", "Agua por red pública (%)", h, None, "factor07"),
       ("desague_red_publica", "Desagüe por red pública (%)", h, None, "factor07"),
       ("piso_de_tierra", "Piso de tierra (%)", h, None, "factor07"),
       ("internet", "Internet en casa (%)", h, None, "factor07")]
CASOS = ["Sin minería", "Gran minería", "Oro informal"]

def correr(sin_ciudades):
    filas = []
    for var, etq, base, filtro, peso in IND:
        df = marcar(base.query(filtro) if filtro else base, sin_ciudades).dropna(subset=[var])
        k = 1 if var in ("anios_educacion", "gasto_vs_linea") else 100
        df["c"] = pd.Categorical(df.caso, categories=CASOS)
        grupos = pd.factorize(df.ubigeo)[0]
        fila = dict(indicador=etq, variable=var)
        for c in CASOS:
            s = df[df.caso == c]
            fila[c] = np.average(s[var], weights=s[peso]) * k
        for nombre, extra in [("zona", " + C(area) + C(region) + C(anio)"),
                              ("zona_y_pobreza", " + C(area) + C(region) + C(nivel_economico) + C(anio)")]:
            m = smf.wls(f"{var} ~ C(c){extra}", data=df, weights=df[peso]).fit(
                cov_type="cluster", cov_kwds={"groups": grupos})
            for c in CASOS[1:]:
                kk = f"C(c)[T.{c}]"
                fila[f"dif_{nombre}_{c}"] = m.params[kk] * k
                fila[f"p_{nombre}_{c}"] = m.pvalues[kk]
        filas.append(fila)
    return pd.DataFrame(filas)

R = correr(False); R.round(4).to_csv(T / "casos_emblematicos.csv", index=False)
R2 = correr(True); R2.round(4).to_csv(T / "casos_emblematicos_sin_ciudades.csv", index=False)

# ficha por distrito (cobertura completa: Mapa de Pobreza 2018 + conteos)
nh = marcar(h).groupby("ubigeo").size().rename("hogares_enaho")
F = dist[dist.ubigeo.isin(caso)].set_index("ubigeo")[
    ["departamento", "provincia", "distrito", "poblacion_proy_2020", "pobreza_ic95_inf", "pobreza_ic95_sup",
     "unidades_gran_mediana", "reinfo_explotacion"]].join(nh).fillna({"hogares_enaho": 0})
F.insert(0, "caso", F.index.map(caso))
F.insert(1, "nombre", F.index.map({**GRAN, **ORO}))
F.sort_values(["caso", "pobreza_ic95_inf"]).round(1).to_csv(T / "casos_ficha_distritos.csv")

def mostrar(R, titulo):
    print("\n" + titulo)
    out = R[["indicador"] + CASOS].copy()
    for c in CASOS[1:]:
        for a in ["zona", "zona_y_pobreza"]:
            out[f"{c[:4]} {a}"] = R[f"dif_{a}_{c}"].round(1).astype(str) + np.where(R[f"p_{a}_{c}"] < 0.05, "*", "")
    print(out.round(1).to_string(index=False))

mostrar(R, "Casos emblemáticos (sin Lima Metropolitana ni Callao)")
mostrar(R2, "Igual, pero sin las ciudades de Cajamarca y Puerto Maldonado")
for sc in (False, True):
    G = marcar(h, sc)
    print("\nHogares/distritos ENAHO", "sin ciudades" if sc else "todos", G.groupby("caso").agg(hogares=("hogar", "size"), distritos=("ubigeo", "nunique")).to_dict())
print(F.groupby("caso").agg(distritos=("distrito", "size"), poblacion=("poblacion_proy_2020", "sum")))

# ---------- Figura ----------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
COL = {"Gran minería": "#257de0", "Oro informal": "#f47230"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": GRID, "xtick.color": TXT2, "ytick.color": TXT})
V = ["secundaria_completa", "matriculado", "con_seguro", "essalud", "atendido_en_establecimiento",
     "agua_red_publica", "desague_red_publica", "internet", "pobre"]
CORTO = {"secundaria_completa": "Secundaria completa (25-64)", "matriculado": "Matrícula (12-16)",
         "con_seguro": "Seguro de salud", "essalud": "EsSalud (empleo formal)",
         "atendido_en_establecimiento": "Atención en establecimiento", "agua_red_publica": "Agua red pública",
         "desague_red_publica": "Desagüe red pública", "internet": "Internet", "pobre": "Pobreza monetaria"}
fig, axs = plt.subplots(1, 2, figsize=(13, 6.4), sharey=True)
for ax, c in zip(axs, ["Gran minería", "Oro informal"]):
    a = R2.set_index("variable").loc[V]; b = R.set_index("variable").loc[V]
    ys = np.arange(len(V))[::-1]
    ax.axvline(0, color="#999999", lw=1)
    ax.scatter(b[f"dif_zona_{c}"], ys, s=55, facecolor="white", edgecolor=TXT2, lw=1.3, zorder=3)
    sig = a[f"p_zona_{c}"] < 0.05
    ax.scatter(a[f"dif_zona_{c}"], ys, s=75, color=COL[c], alpha=np.where(sig, 1, 0.4), edgecolor="white", lw=1.2, zorder=4)
    for y, d_, s_ in zip(ys, a[f"dif_zona_{c}"], sig):
        ax.text(d_, y + 0.3, (f"{d_:+.0f}" if round(d_) != 0 else "0") + (" *" if s_ else ""), ha="center", fontsize=9.5,
                color=TXT if s_ else TXT2, fontweight="bold" if s_ else "normal")
    ax.set_yticks(ys, [CORTO[v] for v in V]); ax.set_xlim(-20, 12); ax.set_ylim(-0.6, len(V) - 0.1)
    ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    ax.set_xlabel("puntos porcentuales vs. distritos sin minería parecidos", color=TXT2)
    n = {"Gran minería": "9 distritos sede de grandes minas (597 hogares)", "Oro informal": "20 distritos de oro informal (1 030 hogares)"}[c]
    ax.set_title(f"{c}\n", loc="left", fontsize=13, fontweight="bold", color=TXT)
    ax.text(0, 1.01, n, transform=ax.transAxes, fontsize=9.5, color=TXT2)
fig.suptitle("Gran minería vs. oro informal: el contraste está en la formalidad, no en la plata",
             x=0.01, ha="left", y=0.995, fontsize=15, fontweight="bold")
fig.text(0.01, 0.925, "Sin Lima ni Callao. Gran minería: Las Bambas, Constancia, Cuajone-Quellaveco, Toquepala, Yanacocha (La Encañada), "
         "Cerro Corona, Antamina, Antapaccay, Cerro Verde.\nOro informal: Madre de Dios, Pataz y Sandia-Carabaya-Ananea (Puno). "
         "Zonas parecidas = misma área urbano/rural, región natural y año. * = diferencia clara (p < 0,05).",
         fontsize=9.2, color=TXT2, va="top")
fig.legend([Line2D([], [], marker="o", ls="", ms=8, mfc="#555555", mec="white"),
            Line2D([], [], marker="o", ls="", ms=8, mfc="white", mec=TXT2, mew=1.3)],
           ["Sin las capitales (Cajamarca, Puerto Maldonado)", "Incluyendo esas dos ciudades"],
           loc="lower right", ncol=2, frameon=False, fontsize=9.5)
fig.subplots_adjust(top=0.78, bottom=0.16, left=0.2, right=0.98, wspace=0.08)
fig.text(0.01, 0.01, "Fuente: INEI, ENAHO 2022-2024; MINEM; INGEMMET (REINFO).", fontsize=8, color=TXT2)
fig.savefig(RAIZ / "figuras" / "06_casos_emblematicos.png", dpi=200); plt.close(fig)
