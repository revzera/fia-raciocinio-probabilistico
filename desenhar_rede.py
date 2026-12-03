"""Gera figuras/rede_bayesiana.png: o grafo da rede com as CPTs ao lado de cada nó."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

import rede_bayesiana as rb

POS = {
    "Str": (2.0, 9.0), "Flw": (6.0, 9.0),
    "R": (4.0, 6.6), "V": (4.0, 4.2),
    "B": (7.6, 4.2), "K": (10.2, 4.2),
    "Li": (7.6, 1.6),
}
ARESTAS = [("Str", "R"), ("Flw", "R"), ("R", "V"),
           ("V", "Li"), ("B", "Li"), ("K", "Li")]
RAIO = 0.55


def no(ax, nome):
    x, y = POS[nome]
    ax.add_patch(plt.Circle((x, y), RAIO, fc="#dbe8f7", ec="#1f4e79", lw=1.8, zorder=3))
    ax.text(x, y, nome, ha="center", va="center", fontsize=14,
            fontweight="bold", style="italic", zorder=4)


def aresta(ax, a, b):
    (x1, y1), (x2, y2) = POS[a], POS[b]
    d = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    ini = (x1 + ux * RAIO, y1 + uy * RAIO)
    fim = (x2 - ux * RAIO, y2 - uy * RAIO)
    ax.add_patch(FancyArrowPatch(ini, fim, arrowstyle="-|>", mutation_scale=22,
                                 lw=1.6, color="#333", shrinkA=0, shrinkB=0, zorder=5))


def tabela(ax, x, y, cabecalho, linhas, largura=None):
    t = ax.table(cellText=linhas, colLabels=cabecalho, cellLoc="center",
                 bbox=[x, y, largura or 0.6 * len(cabecalho), 0.32 * (len(linhas) + 1)],
                 transform=ax.transData)
    t.auto_set_font_size(False)
    t.set_fontsize(9)
    for (r, _), c in t.get_celld().items():
        c.set_linewidth(0.6)
        if r == 0:
            c.set_facecolor("#eeeeee")
            c.set_text_props(fontweight="bold")


def main():
    fig, ax = plt.subplots(figsize=(13, 10.5))
    ax.set_xlim(-2.6, 13.4)
    ax.set_ylim(-1.6, 11.2)
    ax.set_aspect("equal")
    ax.axis("off")

    for a, b in ARESTAS:
        aresta(ax, a, b)
    for n in POS:
        no(ax, n)

    f = lambda p: f"{p:g}"

    tabela(ax, -2.4, 9.9, ["Str", "P(Str)"],
           [[s, f(p)] for s, p in rb.P_Str.items()], largura=3.4)
    tabela(ax, 7.0, 9.6, ["P(Flw)"], [[f(rb.P_Flw)]], largura=1.2)
    tabela(ax, 8.3, 4.95, ["P(B)"], [[f(rb.P_B)]], largura=1.0)
    tabela(ax, 10.9, 4.0, ["P(K)"], [[f(rb.P_K)]], largura=1.0)

    linhas_r = [[s, "t" if w else "f", f(p)] for (s, w), p in rb.P_R.items()]
    tabela(ax, -2.5, 4.6, ["Str", "Flw", "P(R)"], linhas_r, largura=4.2)

    tabela(ax, 0.6, 2.2, ["R", "P(V)"],
           [["t", f(rb.P_V[True])], ["f", f(rb.P_V[False])]], largura=1.8)

    linhas_li = [["t" if v else "f", "t" if b else "f", "t" if k else "f", f(p)]
                 for (v, b, k), p in rb.P_Li.items()]
    tabela(ax, 9.0, -1.4, ["V", "B", "K", "P(Li)"], linhas_li, largura=3.4)

    ax.set_title("Rede bayesiana — farol de bicicleta com dínamo\n"
                 "(probabilidades de valor t; P(X=f) = 1 − P(X=t))", fontsize=13)

    out = Path(__file__).parent / "figuras" / "rede_bayesiana.png"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, dpi=160, bbox_inches="tight")
    print(f"salvo em {out}")


if __name__ == "__main__":
    main()
