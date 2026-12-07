"""
Numbers and figures for Lecture 25: Review and Synthesis I (Div, 2026-12-07).

Run from the course root:

    python3 slides/figures/make_lecture25.py

A review class built on questions, with one example throughout: Christmas
trees in a small town, Q in trees a week, with the same demand curve in both
halves (Div, 2026-12-07: one example, not a food truck). No number matches
the study guide, the practice exam, or the decks.

    demand   Q = 180 - 2P, or P = 90 - Q/2

Part 1, Pine Hollow is the only tree lot in town (a firm that sets its price).
Each tree costs it $30 from the farm:

    MC       $30, so MR = 90 - Q
    E        MR = MC at 60 trees, price 90 - 60/2 = $60
    F        demand meets MC at 120 trees
    CS $900, PS $1,800, DWL $900
    reading demand: at $60 it sells 60 trees; the 40th buyer's WTP is $70
    MR of the 21st tree: 79.50 x 21 - 80 x 20 = $69.50, below its $79.50
             price; the other 20 trees each sell for 50 cents less
    MR of the 61st tree: 59.50 x 61 - 60 x 60 = $29.50, below its $59.50
             price; the other 60 trees each sell for 50 cents less
    markup (60 - 30)/60 = 0.5, so elasticity 2; checked with the percentage
             formula: $60 to $70 is +1/6, 60 to 40 trees is -1/3, so 2
    a second lot opens: elasticity 4, markup 1/4, price $40

Part 2, next year many lots sell trees (a competitive market). Market supply
from the lots' marginal costs:

    supply   Q = 4P - 120, or P = 30 + Q/4
    E        $50, 80 trees
    at $70   buyers want 40, lots offer 160; at $40, buyers want 100, lots offer 40
    a snowy December: demand up by 60 trees at every price; at the old $50,
             buyers want 140 and lots offer 80; new equilibrium $60, 120 trees
    a pest destroys trees: supply shifts left by 60 at every price,
             Q = 4P - 180; new equilibrium $60, 60 trees; at the old $50,
             buyers want 80 and lots offer 20, excess demand of 60
    a $30 tax on each tree: buyers pay $70, lots keep $40, 40 trees;
             buyers bear $20 of the $30, revenue $1,200, DWL $600
    a $40 price ceiling: lots offer 40, buyers want 100, excess demand of
             60; 40 trees sold, DWL $600

Every value a slide quotes is on a labelled tick, every 20 trees and $10.

Output, in slides/img/:
  lot-demand.svg      Pine Hollow's demand curve alone
  lot-choice.svg      E at 60 trees and $60, where MR meets MC
  lot-surplus.svg     CS, PS, and DWL shaded, the $60 price as a solid black line
  trees.svg           market demand and supply, nothing marked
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

ROOT = Path(__file__).resolve().parents[2]
IMG = ROOT / "slides" / "img"
SCRATCH = Path(os.environ["FIG_PREVIEW_DIR"]) if os.environ.get("FIG_PREVIEW_DIR") else None

INK = "#1a1a1a"
GRID = "#c8c8c8"
RULE = "#595a5b"
DEMAND = "#0072B2"
COST = "#8f4100"
CS_AREA = "#d2e7f5"
PS_AREA = "#fae2cc"
TAX_AREA = "#cdeee3"
LOST = "#b8b8b8"
SIDE = (8.8, 6.0)
FONT = 26
DASH = (0, (4, 3))

plt.rcParams.update({
    "font.family": ["Lato", "Fira Sans", "sans-serif"], "font.size": FONT,
    "svg.fonttype": "path", "pdf.fonttype": 42, "axes.edgecolor": RULE,
    "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
})


# ------------------------------------------------------------ demand
def qd(p):
    return 180 - 2 * p


def p_dem(q):
    return 90 - F(q) / 2


# ------------------------------------------ Part 1: Pine Hollow, the only lot
MC = F(30)


def mr(q):
    return 90 - F(q)


def revenue(q):
    return p_dem(q) * q


Q_E = 90 - MC                                     # MR = MC
P_E = p_dem(Q_E)
Q_F = qd(MC)
CS = F(1, 2) * Q_E * (90 - P_E)
PS = (P_E - MC) * Q_E
DWL = F(1, 2) * (Q_F - Q_E) * (P_E - MC)
MARKUP = (P_E - MC) / P_E
assert (Q_E, P_E, Q_F) == (60, 60, 120) and mr(Q_E) == MC
assert (CS, PS, DWL) == (900, 1800, 900)
assert (p_dem(61), revenue(61) - revenue(60)) == (F(119, 2), F(59, 2))   # $59.50, MR $29.50
assert p_dem(61) - (revenue(61) - revenue(60)) == 30 == 60 * F(1, 2)     # 60 trees, 50 cents each
assert MARKUP == F(1, 2) and 1 / MARKUP == 2 and F(P_E, Q_E) * 2 == 2   # elasticity 2 two ways
assert qd(70) == 40 and -(F(40 - 60, 60)) / F(70 - 60, 60) == 2          # percentage formula
P_RIVAL = MC / (1 - F(1, 4))                       # markup rule with elasticity 4
assert qd(60) == 60 and p_dem(40) == 70                          # reading the demand curve both ways
assert (p_dem(20), p_dem(21), revenue(21), revenue(20)) == (80, F(159, 2), F(3339, 2), 1600)
assert revenue(21) - revenue(20) == F(139, 2) and p_dem(21) - F(139, 2) == 10 == 20 * F(1, 2)   # MR of the 21st: $69.50
assert P_RIVAL == 40 and (P_RIVAL - MC) / P_RIVAL == F(1, 4)


# ------------------------------------------- Part 2: many lots next year
def qs(p, shift=0):
    return 4 * p - 120 - shift


def p_sup(q, shift=0, tax=0):
    return 30 + F(q + shift, 4) + tax


P0 = F(300, 6)
Q0 = qd(P0)
assert (P0, Q0, qs(P0)) == (50, 80, 80)
assert (qd(60), qs(60), qs(60) - qd(60)) == (60, 120, 60)             # excess supply at $60
assert (F(1, 2) * Q0 * (90 - P0), F(1, 2) * Q0 * (P0 - 30)) == (1600, 800)   # CS and PS at E, no DWL
assert (qd(70), qs(70)) == (40, 160) and (qd(40), qs(40)) == (100, 40)   # at $70 and at $40
assert (qd(50) + 60, qs(50)) == (140, 80)                              # demand up 60: excess demand at $50
assert F(360, 6) == 60 and qd(60) + 60 == 120 == qs(60)                 # new equilibrium: $60, 120 trees
P1 = F(360, 6)                                                         # pest: 180 - 2P = 4P - 180
assert (P1, qd(P1), qs(P1, 60)) == (60, 60, 60)
assert (qd(50), qs(50, 60), qd(50) - qs(50, 60)) == (80, 20, 60)      # excess demand at the old $50
TAX = 30
P_BUY = F(300 + 4 * TAX, 6)                                            # 180 - 2P = 4(P - t) - 120
P_KEEP = P_BUY - TAX
Q_TAX = qd(P_BUY)
assert (P_BUY, P_KEEP, Q_TAX, qs(P_KEEP)) == (70, 40, 40, 40)
assert (P_BUY - P0, P0 - P_KEEP) == (20, 10)                           # buyers bear $20, lots $10
REVENUE = TAX * Q_TAX
DWL_TAX = F(1, 2) * (Q0 - Q_TAX) * TAX
assert (REVENUE, DWL_TAX) == (1200, 600)
CEIL = 40
assert (qs(CEIL), qd(CEIL), qd(CEIL) - qs(CEIL)) == (40, 100, 60)
DWL_CEIL = F(1, 2) * (Q0 - qs(CEIL)) * (p_dem(qs(CEIL)) - p_sup(qs(CEIL)))
assert (p_dem(40), p_sup(40), DWL_CEIL) == (70, 40, 600)
for v in (P_E, MC, P0, 60, P1, P_BUY, P_KEEP, CEIL, p_dem(40), p_sup(40), P_RIVAL):
    assert v % 10 == 0
for v in (Q_E, Q_F, Q0, 60, 120, qs(P1, 60), 20, Q_TAX, 100):
    assert v % 20 == 0


# ------------------------------------------------------------- drawing
def money(x):
    return f"${float(x):,.0f}"


def save(fig, name):
    out = IMG / name
    fig.savefig(out, format="svg")
    if SCRATCH:
        fig.savefig(SCRATCH / f"{out.stem}.png", format="png", dpi=110)
    plt.close(fig)
    print(f"wrote {out.relative_to(ROOT)}")


def axes():
    fig, ax = plt.subplots(figsize=SIDE, dpi=100)
    ax.set_xlim(0, 180 * 1.05)
    ax.set_ylim(0, 90 * 1.06)
    ax.set_xticks(range(0, 181, 20))
    ax.set_yticks(range(0, 91, 10))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: money(y)))
    ax.grid(color=GRID, lw=1, zorder=0)
    ax.set_axisbelow("line")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(length=0, pad=8, labelsize=FONT - 4)
    ax.set_xlabel("Q (trees a week)", fontsize=FONT - 2, labelpad=8)
    ax.set_ylabel("P (dollars a tree)", fontsize=FONT - 2, labelpad=8)
    fig.subplots_adjust(left=0.14, right=0.97, top=0.97, bottom=0.15)
    return fig, ax


def seg(ax, x0, y0, x1, y1, color, ls="-", lw=4):
    ax.plot([float(x0), float(x1)], [float(y0), float(y1)], color=color, lw=lw, ls=ls,
            solid_capstyle="round", zorder=5)


def label(ax, x, y, text, color, dx=8, dy=6, ha="left", va="bottom", fs=FONT):
    ax.annotate(text, xy=(float(x), float(y)), xytext=(dx, dy), textcoords="offset points",
                ha=ha, va=va, fontsize=fs, color=color, fontweight="bold", zorder=8)


def guides(ax, q, p, down=True, across=True):
    q, p = float(q), float(p)
    if across:
        ax.plot([0, q], [p, p], color=INK, lw=2.2, ls=DASH, zorder=4)
    if down:
        ax.plot([q, q], [0, p], color=INK, lw=2.2, ls=DASH, zorder=4)


def point(ax, q, p, text="", dx=10, dy=6, ha="left", va="bottom"):
    ax.plot(float(q), float(p), marker="o", ms=12, color=INK, zorder=9)
    if text:
        label(ax, q, p, text, INK, dx, dy, ha=ha, va=va)


def fill(ax, xs, lo, hi, color):
    ax.fill_between([float(x) for x in xs], [float(v) for v in lo], [float(v) for v in hi],
                    color=color, lw=0, zorder=1)


def area_label(ax, x, y, text, fs=FONT - 2):
    ax.text(float(x), float(y), text, ha="center", va="center", fontsize=fs, color=INK,
            fontweight="bold", zorder=8)


def lot_axes():
    fig, ax = axes()
    seg(ax, 0, 90, 180, 0, DEMAND)
    seg(ax, 0, 90, 90, 0, DEMAND, ls=DASH, lw=3.4)
    seg(ax, 0, MC, 186, MC, COST)
    label(ax, 96, p_dem(96), "Demand", DEMAND, dx=6, dy=6)
    label(ax, 76, mr(76), "MR", DEMAND, dx=10, dy=0, va="center")
    label(ax, 186, MC, "MC", COST, dx=-4, dy=6, ha="right")
    return fig, ax


def fig_lot_demand():
    fig, ax = axes()
    seg(ax, 0, 90, 180, 0, DEMAND)
    label(ax, 96, p_dem(96), "Demand", DEMAND, dx=6, dy=6)
    save(fig, "lot-demand.svg")


def fig_lot_choice():
    fig, ax = lot_axes()
    guides(ax, Q_E, P_E)
    point(ax, Q_E, MC)
    point(ax, Q_E, P_E, "E", dx=10, dy=6)
    save(fig, "lot-choice.svg")


def fig_lot_surplus():
    fig, ax = lot_axes()
    fill(ax, [0, Q_E], [P_E, P_E], [90, p_dem(Q_E)], CS_AREA)
    fill(ax, [0, Q_E], [MC, MC], [P_E, P_E], PS_AREA)
    fill(ax, [Q_E, Q_F], [MC, MC], [p_dem(Q_E), p_dem(Q_F)], LOST)
    ax.plot([0, float(Q_E)], [float(P_E), float(P_E)], color=INK, lw=3.4, zorder=6)   # the price, in black
    guides(ax, Q_E, P_E, across=False)
    point(ax, Q_E, P_E, "E", dx=10, dy=6)
    area_label(ax, 18, 68, "CS")
    area_label(ax, 26, 45, "PS")
    area_label(ax, 80, 40, "DWL")
    save(fig, "lot-surplus.svg")


def trees_axes(shift=False, tax=False):
    fig, ax = axes()
    seg(ax, 0, 90, 180, 0, DEMAND)
    seg(ax, 0, 30, 180, p_sup(180), COST)
    label(ax, 140, p_dem(140), "Demand", DEMAND, dx=6, dy=6)
    label(ax, 150, p_sup(150), "Supply", COST, dx=6, dy=-6, va="top")
    if shift:
        seg(ax, 0, p_sup(0, 60), 180, p_sup(180, 60), COST, ls=DASH, lw=3.4)
        label(ax, 112, p_sup(112, 60), "New supply", COST, dx=-8, dy=8, ha="right")
    if tax:
        seg(ax, 0, p_sup(0, 0, TAX), 160, p_sup(160, 0, TAX), COST, ls=DASH, lw=3.4)
        label(ax, 104, p_sup(104, 0, TAX), "Supply with tax", COST, dx=-8, dy=8, ha="right")
    return fig, ax


def fig_trees():
    fig, ax = trees_axes()
    save(fig, "trees.svg")


def gap(ax, q0, q1, p, text, color=INK):
    ax.plot([float(q0), float(q1)], [float(p), float(p)], color=color, lw=2.6, ls=DASH, zorder=6)
    for q in (q0, q1):
        ax.plot([float(q), float(q)], [0, float(p)], color=color, lw=1.6, ls=DASH, zorder=3)
    if text:
        label(ax, (q0 + q1) / 2, p, text, color, dx=0, dy=6, ha="center")


if __name__ == "__main__":
    print(f"Pine Hollow: E = {Q_E} trees at {money(P_E)}, F = {Q_F}; CS {money(CS)}, PS {money(PS)}, DWL {money(DWL)}; "
          f"markup {float(MARKUP)}, elasticity {float(1 / MARKUP)}; with a second lot {money(P_RIVAL)}")
    print(f"many lots: E = {Q0} at {money(P0)}; pest E' = {qd(P1)} at {money(P1)}; tax: buyers {money(P_BUY)}, "
          f"lots {money(P_KEEP)}, {Q_TAX} trees, revenue {money(REVENUE)}, DWL {money(DWL_TAX)}; "
          f"ceiling: {qs(CEIL)} sold, DWL {money(DWL_CEIL)}")
    fig_lot_demand()
    fig_lot_choice()
    fig_lot_surplus()
    fig_trees()
