"""Estilo común de todos los gráficos: colores, tipografía, títulos, fuente y números con coma decimal."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

TXT, TXT2, GRID, CERO = "#191919", "#5f5f5f", "#e6e6e6", "#8c8c8c"
COLOR = {"Solo formal": "#257de0", "Solo informal": "#f47230", "Formal + informal": "#00b894",
         "Gran minería": "#257de0", "Oro informal": "#f47230",
         "Presencia menor": "#c4c4c4", "Sin minería": "#8a8a8a"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11.5, "text.color": TXT,
    "axes.labelcolor": TXT2, "axes.labelsize": 11, "xtick.color": TXT2, "ytick.color": TXT,
    "xtick.labelsize": 10.5, "ytick.labelsize": 11.5, "xtick.major.size": 0, "ytick.major.size": 0,
    "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.titlesize": 12.5, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlepad": 10,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.dpi": 200, "legend.frameon": False,
})


def num(v, dec=0, signo=False):
    """Número a la peruana: coma decimal, espacio de miles y signo menos tipográfico. '-0' se muestra como '0'."""
    s = f"{v:+,.{dec}f}" if signo else f"{v:,.{dec}f}"
    s = s.replace(",", " ").replace(".", ",").replace("-", "−")
    return "0" if s.lstrip("+−").strip("0, ") == "" else s


def margenes(fig, arriba, abajo, izq=None, der=0.98, **kw):
    """Márgenes en pulgadas para arriba/abajo (así el título y la fuente nunca chocan con el gráfico)."""
    h = fig.get_figheight()
    fig.subplots_adjust(top=1 - arriba / h, bottom=abajo / h, right=der, **({"left": izq} if izq else {}), **kw)


def coma(ax, eje="x", dec=None):
    """Marcas del eje con coma decimal."""
    f = FuncFormatter(lambda v, _: num(v, dec if dec is not None else (0 if float(v).is_integer() else 1)))
    (ax.xaxis if eje == "x" else ax.yaxis).set_major_formatter(f)


def titulos(fig, titulo, subtitulo=None, arriba=0.25):
    """Título en negrita y bajada en gris, alineados a la izquierda (posiciones en pulgadas desde arriba)."""
    h = fig.get_figheight()
    fig.text(0.012, 1 - arriba / h, titulo, fontsize=17, fontweight="bold", color=TXT, ha="left", va="top")
    if subtitulo:
        fig.text(0.012, 1 - (arriba + 0.42) / h, subtitulo, fontsize=11.5, color=TXT2,
                 ha="left", va="top", linespacing=1.45)


def fuente(fig, texto, abajo=0.15):
    fig.text(0.012, abajo / fig.get_figheight(), texto, fontsize=8.5, color=TXT2, ha="left", va="bottom", linespacing=1.4)


def valor_y_ic(ax, y, d, lo, hi, color, sig, etiqueta, pad):
    """Punto con su intervalo de confianza y la cifra a la derecha del intervalo (nunca encima de la línea)."""
    ax.hlines(y, lo, hi, color=color, lw=2.4, alpha=0.9 if sig else 0.35, capstyle="round")
    ax.scatter(d, y, s=80, color=color, alpha=1 if sig else 0.5, edgecolor="white", lw=1.5, zorder=3)
    ax.text(hi + pad, y, etiqueta + (" *" if sig else ""), va="center", ha="left", fontsize=10.5,
            color=TXT if sig else TXT2, fontweight="bold" if sig else "normal")
