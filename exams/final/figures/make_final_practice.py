"""
Figures and numbers for the final practice exam (exams/final/final-practice-content.tex).
Every number the exam and its solutions quote is asserted here.

Run from the course root:

    python3 exams/final/figures/make_final_practice.py

Long-form question 1, Campus Threads, a price-setting firm:

    demand  Q = 350 - 5P, or P = 70 - Q/5     (Q in hoodies a week)
    MC = $30 a hoodie, no fixed cost in the story
    profit maximum E: 100 hoodies at $50, where MR = MC
    the shop as a price-taker C: P = MC = $30, Q = 200, where demand meets MC
    markups 0.4 at E and 0 for a price-taker; the markup rule gives elasticity 2.5 at E
    MC rises to $50, drawn on a reprint of the first figure: the only shop goes to
    50 hoodies at $60 (up 20%), the competitive market to 100 hoodies at $50 (up 67%)

Long-form question 2, a quarry and an inn, an external cost:

    price $90 a truckload                     (Q in truckloads a week)
    MPC rises from $30 by $0.50 a truckload   MSC rises from $30 by $1 a truckload
    A = 120 truckloads where P = MPC          B = 60 truckloads where P = MSC
    Pigouvian tax $30, the MEC at B

Areas are calculated in one long-form question only (Div, 2026-12-04): Part 2 (b) asks
for CS = $1,000 and PS = $2,000, and the quarry question is shading only. The keys name
each shaded area without a dollar amount.

Same drawing style as the Midterm 2 practice exams: demand and MSC in blue, costs in
the rust, shading under the gridlines, axes labelled P and Q, and every value a
question reads off a graph on a labelled tick. The axes run a little past the last tick.
The quarry graphs are drawn at 4.6 by 3.4 inches. Two to a row they print about 3.36
inches wide, so their 14 point tick labels print at about 10 points.

Output, in exams/final/figures/:
  hoodies.pdf          demand, MR, and MC on a grid, nothing marked;
                       printed on the front of sheet 2 and again on the back for part (e)
  hoodies-key.pdf      adds E, C, the price line, and the three shaded areas with a key
  hoodies-cost-key.pdf  part (e) key: adds the new MC line at $50 and E' (50, $60)
  quarry.pdf           the price, the MPC line, and the MSC line, nothing marked
  quarry-ab.pdf        key for Graph 1: points A and B
  quarry-external.pdf  key for Graph 2: the total external cost at A
  quarry-profit.pdf    key for Graph 3: the quarry's profit at A
"""
import glob as _glob
import os
from fractions import Fraction as F
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import Patch, Polygon
from matplotlib.ticker import FuncFormatter

matplotlib.use("Agg")

for f in Path.home().glob("Library/Fonts/FiraSans-*.otf"):
    font_manager.fontManager.addfont(str(f))
for pat in ("/usr/local/texlive/*/texmf-dist/fonts/truetype/typoland/lato/*.ttf",
            str(Path.home() / "Library/Fonts/Lato-*.ttf")):
    for f in _glob.glob(pat):
        font_manager.fontManager.addfont(f)

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "exams" / "final" / "figures"
SCRATCH = Path(os.environ["FIG_PREVIEW_DIR"]) if os.environ.get("FIG_PREVIEW_DIR") else None

INK, GRID, BLUE, RUST = "#1a1a1a", "#c8c8c8", "#0072B2", "#8f4100"
CS_AREA, PS_AREA, DWL_AREA, EXT_AREA = "#d2e7f5", "#fae2cc", "#b8b8b8", "#cdeee3"
FONT, TICK = 15, 14
SIZE = (7.2, 4.6)
GUIDE = (0, (4, 3))
DASH = (0, (6, 3))

plt.rcParams.update({
    "font.family": ["Lato", "Fira Sans", "sans-serif"], "font.size": FONT,
    "pdf.fonttype": 42, "axes.edgecolor": INK, "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK,
})


# ------------------------------------------------------------ the numbers
# Question 1: Campus Threads.
A0, SLOPE, MC = F(70), F(1, 5), F(30)                       # P = A0 - SLOPE * Q


def price(q):
    return A0 - SLOPE * q


def quantity(p):
    return (A0 - p) / SLOPE


def revenue(q):
    return price(q) * q


Q_STAR = (A0 - MC) / (2 * SLOPE)
P_STAR = price(Q_STAR)
Q_F = quantity(MC)
assert (Q_STAR, P_STAR, Q_F) == (100, 50, 200)
assert quantity(0) == 350 and A0 - 2 * SLOPE * 175 == 0     # demand reaches zero at 350, MR at 175
assert A0 - 2 * SLOPE * Q_STAR == MC                         # MR = MC at 100 hoodies
assert revenue(101) - revenue(100) < MC < revenue(100) - revenue(99)
# Part 2 (b): consumer and producer surplus at E (the deadweight loss is shaded, not calculated)
assert F(1, 2) * Q_STAR * (A0 - P_STAR) == 1000 and (P_STAR - MC) * Q_STAR == 2000
# the shop as a price-taker: P = MC, and demand gives the quantity
assert quantity(MC) == Q_F == 200 and 350 - 5 * 30 == 200
# Part 2 (d): the markup in each case, and the elasticity the markup rule gives
assert (P_STAR - MC) / P_STAR == F(2, 5) and 1 / F(2, 5) == F(5, 2)
assert P_STAR / Q_STAR * (1 / SLOPE) == F(5, 2)              # the same 2.5 from the demand curve
assert (MC - MC) / MC == 0                                   # a price-taker's markup
assert P_STAR - MC == 20                                     # the shop's margin, $20 a hoodie
assert F(P_STAR, Q_STAR) * 5 == F(5, 2)                      # market demand elasticity at the shop's choice
assert F(MC, quantity(MC)) * 5 == F(3, 4)                    # market demand elasticity at $30, against a flat demand for each shop
# Part 2 (e): the marginal cost of a hoodie rises from $30 to $50. Students draw the new MC
# line on a reprint of the first figure, so every value is on its grid.
MC1 = F(50)
Q1_STAR = (A0 - MC1) / (2 * SLOPE)                           # where the same MR, 70 - 2Q/5, meets the new MC
P1_STAR = price(Q1_STAR)
assert (Q1_STAR, P1_STAR) == (50, 60)
assert A0 - 2 * SLOPE * Q1_STAR == MC1                       # MR is $50 at 50 hoodies
assert (P1_STAR - MC1) / P1_STAR == F(1, 6)                  # the new markup, about 0.17, down from 0.4
assert 1 / ((P1_STAR - MC1) / P1_STAR) == 6                  # so by the markup rule the elasticity is 6
assert F(P1_STAR, Q1_STAR) * 5 == 6                          # and from the demand curve: (P/Q) x 5
assert (F(5, 50), F(5, 100)) == (F(1, 10), F(1, 20))         # a $1 rise loses 5 of 50, against 5 of 100
assert (MC1 - MC, P1_STAR - P_STAR) == (20, 10)              # the shop passes on $10 of the $20
assert (P_STAR - MC, P1_STAR - MC1) == (20, 10)              # its margin falls from $20 to $10 a hoodie
assert quantity(70) == 0                                     # at $70 it would sell nothing
for q, p in ((Q1_STAR, P1_STAR), (Q1_STAR, MC1)):   # on the first figure's grid
    assert q % 50 == 0 and p % 10 == 0
for q, p in ((0, 70), (Q_STAR, P_STAR), (Q_F, MC), (350, 0)):   # every value read is on a labelled tick
    assert price(q) == p and q % 50 == 0 and p % 10 == 0

# Question 2: a quarry and an inn.
PRICE, C0, PRIV, SOC = F(90), F(30), F(1, 2), F(1)


def mpc(q):
    return C0 + PRIV * q


def msc(q):
    return C0 + SOC * q


def mec(q):
    return msc(q) - mpc(q)


Q_A = (PRICE - C0) / PRIV
Q_B = (PRICE - C0) / SOC
assert (Q_A, Q_B) == (120, 60) and mpc(Q_A) == PRICE and msc(Q_B) == PRICE
assert (msc(Q_A), mec(Q_A)) == (150, 60)                     # the 120th truckload costs the inn $60
assert (mpc(Q_B), mec(Q_B)) == (60, 30)                      # the 60th: MEC $30
TAX = mec(Q_B)
assert TAX == 30 and PRICE - TAX == mpc(Q_B) == 60           # after the tax the quarry keeps $60 and stops at B
for q in (0, Q_B, Q_A):                                      # every value read is on a labelled tick
    assert q % 20 == 0 and mpc(q) % 30 == 0 and msc(q) % 30 == 0
print("Campus Threads:", dict(q_star=Q_STAR, p_star=P_STAR, competitive_q=Q_F,
                              markup=(P_STAR - MC) / P_STAR, cost_up_q_star=Q1_STAR, cost_up_p_star=P1_STAR,
                              cost_up_markup=(P1_STAR - MC1) / P1_STAR))
print("quarry:", dict(a=Q_A, b=Q_B, mec_a=mec(Q_A), mec_b=mec(Q_B), tax=TAX))

# Part 1, multiple choice.
assert F(59, 2) * 21 - 30 * 20 == F(39, 2)                   # MR of the 21st cake, $19.50
assert 80 - 50 == 30                                         # shirts: excess demand at $12
assert 500 - 300 == 200                                      # water: buyers left out under the cap
assert (22 - 20, 20 - 19) == (2, 1) and 2 + 1 == 3           # paint: buyers bear $2 of the $3 tax
assert F(1, 2) * 300 + F(1, 2) * 100 == 200 < 240            # bikes: the average value is below $240


# ---------------------------------------------------------------- drawing
def save(fig, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, format="pdf")
    if SCRATCH:
        fig.savefig(SCRATCH / f"{out.stem}.png", format="png", dpi=110)
    plt.close(fig)
    print(f"wrote {out.relative_to(ROOT)}")


def axes(qticks, pticks, qend, pend, xlabel, ylabel, size=SIZE, margins=(0.12, 0.97, 0.97, 0.17)):
    fig, ax = plt.subplots(figsize=size, dpi=100)
    ax.grid(color=GRID, lw=1)
    ax.set_axisbelow("line")           # shading under the grid, grid under the lines
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0, labelsize=TICK)
    ax.set_xlim(0, qend)
    ax.set_ylim(0, pend)
    ax.set_xticks(qticks)
    ax.set_yticks(pticks)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"${y:,.0f}"))
    ax.set_xlabel(xlabel, fontsize=FONT, labelpad=6)
    ax.set_ylabel(ylabel, fontsize=FONT, labelpad=6)
    left, right, top, bottom = margins
    fig.subplots_adjust(left=left, right=right, top=top, bottom=bottom)
    return fig, ax


def seg(ax, x0, y0, x1, y1, color, ls="-", lw=3.2):
    ax.plot([float(x0), float(x1)], [float(y0), float(y1)], color=color, lw=lw, ls=ls,
            solid_capstyle="round", zorder=5)


def label(ax, x, y, text, color=INK, ha="left", va="center", fs=FONT):
    ax.text(float(x), float(y), text, color=color, ha=ha, va=va, fontsize=fs, fontweight="bold", zorder=8)


def fill(ax, pts, color):
    ax.add_patch(Polygon([(float(x), float(y)) for x, y in pts], closed=True, facecolor=color,
                         edgecolor="none", zorder=1))


def point(ax, q, p, name, dx=6, dy=6, ha="left", va="bottom", across=True):
    q, p = float(q), float(p)
    if across:
        ax.plot([0, q], [p, p], color=INK, lw=1.6, ls=GUIDE, zorder=4)
    ax.plot([q, q], [0, p], color=INK, lw=1.6, ls=GUIDE, zorder=4)
    ax.plot(q, p, marker="o", ms=8, color=INK, zorder=9)
    ax.annotate(name, xy=(q, p), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                fontsize=FONT, fontweight="bold", color=INK, zorder=9)


def key(ax, entries, loc):
    """Name each shaded area in a key inside the plot."""
    handles = [Patch(facecolor=c, edgecolor=c) for _, c in entries]
    leg = ax.legend(handles, [t for t, _ in entries], loc=loc, fontsize=TICK, frameon=True,
                    framealpha=1, edgecolor=GRID, handlelength=1.3, handleheight=0.9,
                    borderpad=0.5, labelspacing=0.35)
    leg.set_zorder(10)


def hoodie_axes():
    return axes(range(0, 351, 50), range(0, 71, 10), 368, 75,
                "Q (hoodies a week)", "P (dollars a hoodie)")


def draw_hoodies(out, solution):
    fig, ax = hoodie_axes()
    if solution:
        fill(ax, [(0, A0), (Q_STAR, P_STAR), (0, P_STAR)], CS_AREA)
        fill(ax, [(0, MC), (Q_STAR, MC), (Q_STAR, P_STAR), (0, P_STAR)], PS_AREA)
        fill(ax, [(Q_STAR, MC), (Q_F, MC), (Q_STAR, P_STAR)], DWL_AREA)
    seg(ax, 0, A0, 350, 0, BLUE)
    seg(ax, 0, A0, 175, 0, BLUE, ls=DASH, lw=2.8)
    seg(ax, 0, MC, 368, MC, RUST)
    label(ax, 262, 21, "Demand", BLUE, ha="left", va="bottom")
    label(ax, 150, 12, "MR", BLUE, ha="left", va="bottom")
    label(ax, 366, 31.5, "MC", RUST, ha="right", va="bottom")
    if solution:
        point(ax, Q_STAR, P_STAR, "E", dx=7, dy=5)
        point(ax, Q_F, MC, "C", dx=-7, dy=-6, ha="right", va="top", across=False)
        key(ax, [("Consumer surplus", CS_AREA), ("Producer surplus", PS_AREA),
                 ("Deadweight loss", DWL_AREA)], "upper right")
    save(fig, out)


def draw_cost_key(out):
    """Part 2 (e) key: the first figure reprinted, with the new MC line at $50 drawn and
    E' (50, $60) marked. The old MC line is light."""
    fig, ax = hoodie_axes()
    seg(ax, 0, A0, 350, 0, BLUE)
    seg(ax, 0, A0, 175, 0, BLUE, ls=DASH, lw=2.8)
    seg(ax, 0, MC, 368, MC, "#c9a07e", lw=2.6)
    seg(ax, 0, MC1, 368, MC1, RUST)
    label(ax, 262, 21, "Demand", BLUE, ha="left", va="bottom")
    label(ax, 150, 12, "MR", BLUE, ha="left", va="bottom")
    label(ax, 366, 31.5, "MC", "#8f6a4a", ha="right", va="bottom", fs=TICK)
    label(ax, 366, 51.5, "New MC", RUST, ha="right", va="bottom")
    point(ax, Q1_STAR, P1_STAR, "E\u2032", dx=7, dy=5)
    ax.plot(float(Q1_STAR), float(MC1), marker="o", ms=6, color=INK, zorder=9)
    save(fig, out)


SMALL = (4.6, 3.4)


def quarry_axes():
    return axes(range(0, 141, 20), range(0, 181, 30), 147, 192,
                "Q (truckloads a week)", "P (dollars a truckload)",
                size=SMALL, margins=(0.19, 0.97, 0.96, 0.21))


def quarry_lines(ax):
    seg(ax, 0, PRICE, 147, PRICE, INK, lw=2.6)
    seg(ax, 0, mpc(0), 147, mpc(147), RUST)
    seg(ax, 0, msc(0), 147, msc(147), BLUE)
    label(ax, 3, 95, "Price", INK, ha="left", va="bottom")
    label(ax, 147, mpc(147) + 4, "MPC", RUST, ha="right", va="bottom")
    label(ax, 133, msc(133) + 4, "MSC", BLUE, ha="right", va="bottom")


def draw_quarry(out, kind):
    """kind: None (blank copy), "ab", "external", or "profit"."""
    fig, ax = quarry_axes()
    if kind == "external":
        fill(ax, [(0, mpc(0)), (Q_A, mpc(Q_A)), (Q_A, msc(Q_A))], EXT_AREA)
    if kind == "profit":
        fill(ax, [(0, mpc(0)), (Q_A, PRICE), (0, PRICE)], PS_AREA)
    quarry_lines(ax)
    if kind in ("ab", "external", "profit"):
        point(ax, Q_A, PRICE, "A", dx=-6, dy=6, ha="right", va="bottom", across=False)
    if kind == "ab":
        point(ax, Q_B, PRICE, "B", dx=-6, dy=6, ha="right", va="bottom", across=False)
    names = {"external": ("Total external cost", EXT_AREA), "profit": ("Quarry's profit", PS_AREA)}
    if kind in names:
        key(ax, [names[kind]], "upper left")
    save(fig, out)


if __name__ == "__main__":
    draw_hoodies(OUT / "hoodies.pdf", solution=False)
    draw_hoodies(OUT / "hoodies-key.pdf", solution=True)
    draw_cost_key(OUT / "hoodies-cost-key.pdf")
    draw_quarry(OUT / "quarry.pdf", None)
    for kind in ("ab", "external", "profit"):
        draw_quarry(OUT / f"quarry-{kind}.pdf", kind)
