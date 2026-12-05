"""
Numbers and the new figures for the self-contained final exam study guides
(exams/final/final-study-guide.tex). Run from the course root:

    python3 exams/final/figures/make_final.py

Part I of that guide runs on one firm, Rosa's burrito truck:

    demand  Q = 120 - 10P, or P = 12 - Q/10     (Q in burritos a day)
    MC = $4 a burrito, fixed cost $60 a day
    profit maximum E: 40 burritos at $8, where MR = MC

Parts II and III reuse the figures of the Module IV and Module V notes (the egg
market and the paper mill), so nothing is drawn for them here. Same drawing
style as those notes: a labelled tick every 20 burritos and every $2, every
value the text reads off the figure on a tick, axes labelled P and Q, and the
figure included at scale 0.6, so the 14 point tick labels print at 8.4 points.
"""
import glob as _glob
import os
from fractions import Fraction as F
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import FuncFormatter

matplotlib.use("Agg")
for f in Path.home().glob("Library/Fonts/FiraSans-*.otf"):
    font_manager.fontManager.addfont(str(f))
for pat in ("/usr/local/texlive/*/texmf-dist/fonts/truetype/typoland/lato/*.ttf",
            str(Path.home() / "Library/Fonts/Lato-*.ttf")):
    for f in _glob.glob(pat):
        font_manager.fontManager.addfont(f)

OUT = Path(__file__).resolve().parent
SCRATCH = Path(os.environ["FIG_PREVIEW_DIR"]) if os.environ.get("FIG_PREVIEW_DIR") else None
INK, GRID, DEMAND, COST = "#1a1a1a", "#c8c8c8", "#0072B2", "#8f4100"
CS_AREA, PS_AREA, DWL_AREA = "#d2e7f5", "#fae2cc", "#b8b8b8"
FONT, TICK = 16, 14
GUIDE = (0, (4, 3))
plt.rcParams.update({"font.family": ["Lato", "Fira Sans", "sans-serif"], "font.size": FONT,
                     "pdf.fonttype": 42, "axes.edgecolor": INK, "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK})

# ------------------------------------------------------------ the numbers
A, B, MC, FIXED = F(12), F(1, 10), F(4), F(60)   # P = A - B*Q
X_END, Y_END = 127, F(64, 5)                      # a little past the last ticks, 120 and $12


def price(q):
    return A - B * q


def quantity(p):
    return (A - p) / B


def revenue(q):
    return price(q) * q


def cost(q):
    return FIXED + MC * q


def profit(q):
    return revenue(q) - cost(q)


def tri(base, height):
    return F(1, 2) * base * height


Q_STAR = (A - MC) / (2 * B)
P_STAR = price(Q_STAR)
Q_F = quantity(MC)
assert (Q_STAR, P_STAR, Q_F) == (40, 8, 80)
# the table of five prices
TABLE = [(p, quantity(p), revenue(quantity(p)), cost(quantity(p)), profit(quantity(p))) for p in (10, 9, 8, 7, 6)]
assert TABLE == [(10, 20, 200, 140, 60), (9, 30, 270, 180, 90), (8, 40, 320, 220, 100),
                 (7, 50, 350, 260, 90), (6, 60, 360, 300, 60)]
# marginal revenue of the 40th and the 41st burrito
assert (price(39), revenue(39), price(41), revenue(41)) == (F(81, 10), F(3159, 10), F(79, 10), F(3239, 10))
assert revenue(40) - revenue(39) == F(41, 10) and revenue(41) - revenue(40) == F(39, 10)
assert F(79, 10) - 40 * F(1, 10) == F(39, 10)       # $7.90 gained on the 41st, 10 cents lost on each of 40
# a higher fixed cost: profit falls by the same $40 at every quantity
assert profit(40) - 40 == 60 and all(profit(q) - 40 < 60 for q in (20, 30, 50, 60))
# elasticity: a price rise from $8 to $9
assert (F(9 - 8, 8) * 100, F(30 - 40, 40) * 100) == (F(25, 2), -25) and F(25) / F(25, 2) == 2
assert P_STAR / Q_STAR * (1 / B) == 2               # the same number from the slope
# margin, markup, and the markup rule
assert P_STAR - MC == 4 and (P_STAR - MC) / P_STAR == F(1, 2) == 1 / F(2)
P_RIVAL = MC / (1 - F(1, 5))                        # elasticity 5 after a rival arrives
assert P_RIVAL == 5 and (P_RIVAL - MC) / P_RIVAL == F(1, 5)
# surplus
assert price(20) == 10 and (price(20) - P_STAR, P_STAR - MC, price(20) - MC) == (2, 4, 6)
CS, PS, DWL = tri(Q_STAR, A - P_STAR), (P_STAR - MC) * Q_STAR, tri(Q_F - Q_STAR, P_STAR - MC)
assert (CS, PS, DWL) == (80, 160, 80) and PS - FIXED == profit(Q_STAR) == 100
assert price(60) == 6 and price(60) - MC == 2       # the 60th buyer, priced out
assert price(80) == MC and CS + PS == 240           # the 80th buyer values a burrito at its cost; total surplus at $8
for q in (0, Q_STAR, Q_F, 120):                     # every value read is on a labelled tick
    assert q % 20 == 0 and price(q) % 2 == 0
print("burrito truck:", dict(q_star=Q_STAR, p_star=P_STAR, q_f=Q_F, cs=CS, ps=PS, dwl=DWL,
                             profit=profit(Q_STAR), price_with_rival=P_RIVAL))

# ---------------------------------------------------------------- drawing
PW, PH, LEFT, BOTTOM, TOPROOM = 4.73, 3.3, 0.86, 0.62, 0.6


def style(ax):
    ax.grid(color=GRID, lw=1)
    ax.set_axisbelow("line")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(length=0, labelsize=TICK, pad=3.5)
    ax.set_xlim(0, X_END)
    ax.set_ylim(0, float(Y_END))
    ax.set_xticks(range(0, 121, 20))
    ax.set_yticks(range(0, 13, 2))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"${y:,.0f}"))
    ax.set_xlabel("Q", fontsize=FONT, labelpad=4)
    ax.annotate("P", xy=(0, 1), xycoords="axes fraction", xytext=(0, 4), textcoords="offset points",
                ha="center", va="bottom", fontsize=FONT)


def tx(ax, x, y, s, color=INK, ha="center", va="center", fs=FONT):
    ax.text(float(x), float(y), s, color=color, ha=ha, va=va, fontsize=fs, fontweight="bold", zorder=8)


def curves(ax):
    """Demand, marginal revenue and marginal cost, each named beside its line."""
    ax.plot([0, 120], [12, 0], color=DEMAND, lw=3, solid_capstyle="round", zorder=5)
    ax.plot([0, 60], [12, 0], color=DEMAND, lw=2.6, ls=(0, (5, 3)), zorder=5)
    ax.plot([0, X_END], [4, 4], color=COST, lw=3, solid_capstyle="round", zorder=5)
    tx(ax, 101, 2.6, "Demand", DEMAND, ha="left", va="bottom")
    tx(ax, 53, 2.0, "MR", DEMAND, ha="left", va="bottom")
    tx(ax, X_END - 1, 4.25, "MC", COST, ha="right", va="bottom")


def fill(ax, pts, color):
    ax.fill([x for x, _ in pts], [y for _, y in pts], color=color, lw=0, zorder=1)


def guide(ax, q, p, across=True):
    ax.plot([q, q], [0, p], color=INK, lw=1.5, ls=GUIDE, zorder=4)
    if across:
        ax.plot([0, q], [p, p], color=INK, lw=1.5, ls=GUIDE, zorder=4)


def dot(ax, q, p, name, dx, dy, ha, va):
    ax.plot(q, p, marker="o", ms=8, color=INK, zorder=9)
    ax.annotate(name, xy=(q, p), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                fontsize=FONT, fontweight="bold", zorder=9)


def draw():
    gap = 0.9
    w, h = LEFT + 2 * PW + gap + 0.2, BOTTOM + PH + TOPROOM
    fig = plt.figure(figsize=(w, h), dpi=100)
    a1 = fig.add_axes([LEFT / w, BOTTOM / h, PW / w, PH / h])
    a2 = fig.add_axes([(LEFT + PW + gap) / w, BOTTOM / h, PW / w, PH / h])
    for ax, name in ((a1, "(a) The profit-maximizing choice"), (a2, "(b) Surplus and deadweight loss")):
        style(ax)
        ax.set_title(name, fontsize=FONT, fontweight="bold", pad=22)
        curves(ax)
        guide(ax, 40, 8)
        dot(ax, 40, 8, "E", 7, 6, "left", "bottom")
    a1.plot(40, 4, marker="o", ms=8, color=INK, zorder=9)
    fill(a2, [(0, 12), (40, 8), (0, 8)], CS_AREA)
    fill(a2, [(0, 4), (40, 4), (40, 8), (0, 8)], PS_AREA)
    fill(a2, [(40, 8), (80, 4), (40, 4)], DWL_AREA)
    guide(a2, 80, 4, across=False)
    tx(a2, 6.5, 8.9, "CS")
    tx(a2, 20, 6, "PS")
    tx(a2, 52, 5.3, "DWL")
    fig.savefig(OUT / "burritos.pdf", format="pdf", bbox_inches="tight", pad_inches=0.04)
    if SCRATCH:
        fig.savefig(SCRATCH / "burritos.png", dpi=110, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    print("wrote exams/final/figures/burritos.pdf")


def draw_demand():
    """The demand curve alone, with the 20th buyer's willingness to pay marked."""
    w, h = LEFT + PW + 0.2, BOTTOM + PH + TOPROOM
    fig = plt.figure(figsize=(w, h), dpi=100)
    ax = fig.add_axes([LEFT / w, BOTTOM / h, PW / w, PH / h])
    style(ax)
    ax.plot([0, 120], [12, 0], color=DEMAND, lw=3, solid_capstyle="round", zorder=5)
    tx(ax, 84, 4.2, "Demand", DEMAND, ha="left", va="bottom")
    guide(ax, 20, 10)
    ax.plot(20, 10, marker="o", ms=8, color=INK, zorder=9)
    ax.annotate("20th buyer:\nWTP = $10", xy=(20, 10), xytext=(10, 4), textcoords="offset points",
                ha="left", va="bottom", fontsize=FONT - 1, fontweight="bold", zorder=9)
    fig.savefig(OUT / "burritos-demand.pdf", format="pdf", bbox_inches="tight", pad_inches=0.04)
    if SCRATCH:
        fig.savefig(SCRATCH / "burritos-demand.png", dpi=110, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    print("wrote exams/final/figures/burritos-demand.pdf")


def draw_surplus():
    """Surplus at a price of $8, before marginal revenue is introduced: no MR line."""
    w, h = LEFT + PW + 0.2, BOTTOM + PH + TOPROOM
    fig = plt.figure(figsize=(w, h), dpi=100)
    ax = fig.add_axes([LEFT / w, BOTTOM / h, PW / w, PH / h])
    style(ax)
    fill(ax, [(0, 12), (40, 8), (0, 8)], CS_AREA)
    fill(ax, [(0, 4), (40, 4), (40, 8), (0, 8)], PS_AREA)
    fill(ax, [(40, 8), (80, 4), (40, 4)], DWL_AREA)
    ax.plot([0, 120], [12, 0], color=DEMAND, lw=3, solid_capstyle="round", zorder=5)
    ax.plot([0, X_END], [4, 4], color=COST, lw=3, solid_capstyle="round", zorder=5)
    ax.plot([0, X_END], [8, 8], color=INK, lw=2, zorder=4)
    tx(ax, 101, 2.6, "Demand", DEMAND, ha="left", va="bottom")
    tx(ax, X_END - 1, 4.25, "MC", COST, ha="right", va="bottom")
    tx(ax, X_END - 1, 8.25, "Price", ha="right", va="bottom")
    guide(ax, 40, 8, across=False)
    guide(ax, 80, 4, across=False)
    ax.plot(40, 8, marker="o", ms=8, color=INK, zorder=9)
    tx(ax, 9, 9.2, "CS")
    tx(ax, 20, 6, "PS")
    tx(ax, 52, 5.3, "DWL")
    fig.savefig(OUT / "burritos-surplus.pdf", format="pdf", bbox_inches="tight", pad_inches=0.04)
    if SCRATCH:
        fig.savefig(SCRATCH / "burritos-surplus.png", dpi=110, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    print("wrote exams/final/figures/burritos-surplus.pdf")


if __name__ == "__main__":
    draw()
    draw_demand()
    draw_surplus()
