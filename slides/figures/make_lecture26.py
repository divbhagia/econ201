"""
Numbers and figures for Lecture 26: Review and Synthesis II (Div, 2026-12-07).

Run from the course root:

    python3 slides/figures/make_lecture26.py

The second review class, on part 3 of the final (market successes and
failures), built on questions like Lecture 25, with a realistic example for
each topic (Div, 2026-12-07). No number matches the Module V notes, the
practice exam, or the decks.

External effects: a strawberry farm sells at the market price, $30 a box. Its
pesticide drifts onto the organic farm next door, which then cannot sell those
crops as organic (Div, 2026-12-09, in place of a Christmas tree farm). Lines
are read off the grid, with no equations on the slides (deck spec rule 65):

    MPC      $10 at zero, $20 at 80 boxes, $30 at 160 boxes
    MSC      $10 at zero, $30 at 80 boxes, $50 at 160 boxes
    A        private choice, P = MPC at 160 boxes
    B        Pareto-efficient output, P = MSC at 80 boxes
    MEC      $20 on the 160th box, $10 on the 80th
    total external cost: $1,600 at A, $400 at B
    Pigouvian tax $10: the farm keeps $20 a box and stops at 80
    farm's profit: $1,600 at A; $1,200 with a cap of 80; $400 with the tax
             (it pays $800 in tax); $800 with compensation (it pays $400)

Private bargaining on the same farm:
    the strawberry farm holds the right to spray: from A to B it loses $400 of profit
             (1/2 x 80 x 10) and the organic farm saves $1,200 (80 x (10 + 20)/2),
             so any payment between $400 and $1,200 leaves both better off
    the organic farm holds the right: from no boxes to B the farm earns $1,200
             (80 x (20 + 10)/2) and the organic farm loses $400 (1/2 x 80 x 10),
             so the same range works; the outcome is B either way

Public goods: the town strings holiday lights around its square, $2,700 for
the season however many families come. WTP falls from $12 to zero at 1,200
families:

    open to all   1,200 families, benefit $7,200, net of the cost $4,500
    $3 ticket     900 families, revenue $2,700 (just the cost), DWL $450

Every value a slide asks for is on a labelled tick.

Lecture format (Div, 2026-12-09): the slides give the answers, so the figures
mark them.

Output, in slides/img/:
  farm-mec.svg        the price line, MPC, and MSC, with the MEC of the 80th box
  farm-ab.svg         A and B
  lights-benefit.svg  the families' demand with MC = 0, the benefit at free entry shaded
  lights-ticket.svg   a $3 ticket: 900 families, the deadweight loss shaded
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
BLUE = "#0072B2"
COST = "#8f4100"
EXT_AREA = "#cdeee3"        # external cost, as in Lecture 21
CS_AREA = "#d2e7f5"         # benefit to families, as in Lecture 23
LOST = "#b8b8b8"            # deadweight loss, as in Lecture 23
DASH = (0, (4, 3))
SIDE = (8.8, 6.0)
FONT = 26

plt.rcParams.update({
    "font.family": ["Lato", "Fira Sans", "sans-serif"], "font.size": FONT,
    "svg.fonttype": "path", "pdf.fonttype": 42, "axes.edgecolor": RULE,
    "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
})


# ------------------------------------------- external effects: the strawberry farm
PRICE = F(30)


def mpc(q):
    return 10 + F(q, 8)


def msc(q):
    return 10 + F(q, 4)


def mec(q):
    return msc(q) - mpc(q)


Q_A = (PRICE - 10) * 8                              # P = MPC
Q_B = (PRICE - 10) * 4                              # P = MSC
TAX = mec(Q_B)
assert (Q_A, Q_B) == (160, 80) and mpc(Q_A) == PRICE == msc(Q_B)
assert (mpc(Q_B), msc(Q_A), mec(Q_A), mec(Q_B), TAX) == (20, 50, 20, 10, 10)
assert mpc(Q_B) == PRICE - TAX                      # with the tax the farm stops at B
EC_A = F(1, 2) * Q_A * mec(Q_A)
EC_B = F(1, 2) * Q_B * mec(Q_B)
PROFIT_A = F(1, 2) * Q_A * (PRICE - 10)
PROFIT_CAP = F(1, 2) * Q_B * ((PRICE - 10) + (PRICE - mpc(Q_B)))
PROFIT_TAX = PROFIT_CAP - TAX * Q_B
PROFIT_COMP = PROFIT_CAP - EC_B
assert (EC_A, EC_B) == (1600, 400)
assert (PROFIT_A, PROFIT_CAP, TAX * Q_B, PROFIT_TAX, PROFIT_COMP) == (1600, 1200, 800, 400, 800)
for v in (PRICE, mpc(Q_B), msc(Q_A), mpc(0)):
    assert v % 10 == 0
for v in (Q_A, Q_B):
    assert v % 20 == 0


# ------------------------------------------- private bargaining on the same farm
LOST_TO_B = F(1, 2) * (Q_A - Q_B) * (PRICE - mpc(Q_B))          # farm's profit on boxes 81 to 160
SAVED_TO_B = (Q_A - Q_B) * (mec(Q_B) + mec(Q_A)) / 2            # organic farm's harm from those boxes
EARNED_TO_B = (Q_B - 0) * ((PRICE - mpc(0)) + (PRICE - mpc(Q_B))) / 2   # farm's profit on boxes 1 to 80
HARM_TO_B = F(1, 2) * Q_B * mec(Q_B)                             # organic farm's harm from them
assert (LOST_TO_B, SAVED_TO_B) == (400, 1200) and (EARNED_TO_B, HARM_TO_B) == (1200, 400)
assert EARNED_TO_B == PROFIT_CAP + (PROFIT_A - PROFIT_CAP) - LOST_TO_B and HARM_TO_B == EC_B


# ------------------------------------------------ public goods: holiday lights
LIGHTS_COST = 2700


def wtp(q):
    return 12 - F(q, 100)


def families(p):
    return 1200 - 100 * p


FEE = 3
Q_FEE = families(FEE)
BENEFIT = F(1, 2) * 1200 * 12
DWL_FEE = F(1, 2) * (1200 - Q_FEE) * FEE
assert (Q_FEE, FEE * Q_FEE, BENEFIT, BENEFIT - LIGHTS_COST, DWL_FEE) == (900, 2700, 7200, 4500, 450)
assert FEE * Q_FEE == LIGHTS_COST and wtp(1200) == 0 and wtp(Q_FEE) == FEE
assert FEE % 3 == 0 and Q_FEE % 300 == 0



# ------------------------------------- asymmetric information: used phones
# Half the phones are good. Seller accepts at least / buyer pays up to.
GOOD_SELL, GOOD_BUY, WORN_SELL, WORN_BUY = 320, 400, 100, 160
HALF = F(1, 2) * GOOD_BUY + F(1, 2) * WORN_BUY
assert HALF == 280 < GOOD_SELL                      # good phones are kept
assert WORN_SELL < WORN_BUY < GOOD_SELL < GOOD_BUY  # worn-out phones still sell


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


def axes(xmax, xstep, ymax, ystep, xlabel, ylabel):
    fig, ax = plt.subplots(figsize=SIDE, dpi=100)
    ax.set_xlim(0, xmax * 1.05)
    ax.set_ylim(0, ymax * 1.06)
    ax.set_xticks(range(0, xmax + 1, xstep))
    ax.set_yticks(range(0, ymax + 1, ystep))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: money(y)))
    ax.grid(color=GRID, lw=1, zorder=0)
    ax.set_axisbelow("line")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(length=0, pad=8, labelsize=FONT - 4)
    ax.set_xlabel(xlabel, fontsize=FONT - 2, labelpad=8)
    ax.set_ylabel(ylabel, fontsize=FONT - 2, labelpad=8)
    fig.subplots_adjust(left=0.14, right=0.97, top=0.97, bottom=0.15)
    return fig, ax


def seg(ax, x0, y0, x1, y1, color, lw=4):
    ax.plot([float(x0), float(x1)], [float(y0), float(y1)], color=color, lw=lw,
            solid_capstyle="round", zorder=5, clip_on=False)


def label(ax, x, y, text, color, dx=8, dy=6, ha="left", va="bottom"):
    ax.annotate(text, xy=(float(x), float(y)), xytext=(dx, dy), textcoords="offset points",
                ha=ha, va=va, fontsize=FONT, color=color, fontweight="bold", zorder=8)


def area(ax, corners, color):
    """A shaded polygon, drawn under the grid (deck spec rule 59)."""
    xs, ys = zip(*[(float(x), float(y)) for x, y in corners])
    ax.fill(xs, ys, color=color, lw=0, zorder=1)


def point(ax, q, p, text, dx, dy, ha="center", va="bottom"):
    """A marked point with a dashed guide down to the quantity axis."""
    ax.plot([float(q)] * 2, [0, float(p)], color=INK, lw=2.2, ls=DASH, zorder=4)
    ax.plot(float(q), float(p), marker="o", ms=12, color=INK, zorder=9, clip_on=False)
    if text:
        label(ax, q, p, text, INK, dx, dy, ha=ha, va=va)


def pointer(ax, text, at, frm):
    """A label set in open space, with a thin arrow to the area it names."""
    ax.annotate(text, xy=(float(at[0]), float(at[1])), xytext=(float(frm[0]), float(frm[1])),
                fontsize=FONT - 4, fontweight="bold", color=INK, ha="left", va="center", zorder=9,
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, shrinkA=2, shrinkB=0, mutation_scale=16))


def inside(ax, x, y, text):
    """A label set inside the area it names."""
    ax.text(x, y, text, fontsize=FONT - 4, fontweight="bold", color=INK, ha="center", va="center",
            linespacing=1.2, zorder=9)


def farm_axes():
    fig, ax = axes(180, 20, 60, 10, "Q (boxes a day)", "P (dollars a box)")
    seg(ax, 0, PRICE, 186, PRICE, INK, lw=3.4)
    seg(ax, 0, mpc(0), 180, mpc(180), COST)
    seg(ax, 0, msc(0), 180, msc(180), BLUE)
    label(ax, 30, PRICE, "Price", INK, dx=0, dy=6)
    # Under MPC at 50 boxes, clear of the A and B guides.
    label(ax, 50, mpc(50), "MPC", COST, dx=0, dy=-10, va="top")
    label(ax, 150, msc(150), "MSC", BLUE, dx=-10, dy=6, ha="right")
    return fig, ax


def mark_a(ax):
    point(ax, Q_A, PRICE, "A", dx=10, dy=-12, ha="left", va="top")


def mark_b(ax):
    point(ax, Q_B, PRICE, "B", dx=-10, dy=8, ha="right")


def fig_farm_mec():
    """The MEC of the 80th box, the gap between MSC and MPC there, shown on the
    graph rather than in a bullet (Div, 2026-12-09)."""
    fig, ax = farm_axes()
    ax.annotate("", xy=(Q_B, float(msc(Q_B))), xytext=(Q_B, float(mpc(Q_B))), zorder=9,
                arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=2.4, shrinkA=0, shrinkB=0, mutation_scale=20))
    pointer(ax, f"MEC of the 80th\nbox = {money(mec(Q_B))}", (Q_B + 1, 25), (98, 9))
    save(fig, "farm-mec.svg")


def fig_farm_ab():
    fig, ax = farm_axes()
    mark_a(ax)
    mark_b(ax)
    save(fig, "farm-ab.svg")


def lights_axes():
    fig, ax = axes(1200, 300, 12, 3, "Q (families)", "P (dollars a family)")
    seg(ax, 0, 12, 1200, 0, BLUE)
    seg(ax, 0, 0, 1200, 0, COST, lw=7)
    label(ax, 450, wtp(450), "Demand", BLUE, dx=8, dy=6)
    label(ax, 450, 0, "MC = 0", COST, dx=0, dy=10)
    return fig, ax


def fig_lights_benefit():
    """Free to all: every family that values the lights sees them."""
    fig, ax = lights_axes()
    area(ax, [(0, 0), (0, 12), (1200, 0)], CS_AREA)
    ax.plot(1200, 0, marker="o", ms=12, color=INK, zorder=9, clip_on=False)
    inside(ax, 300, 4.2, f"Benefit to families\n{money(BENEFIT)}")
    save(fig, "lights-benefit.svg")


def fig_lights_ticket():
    """A $3 ticket: 900 families buy one; the other 300 stay out."""
    fig, ax = lights_axes()
    area(ax, [(Q_FEE, 0), (Q_FEE, FEE), (1200, 0)], LOST)
    ax.plot([0, 1260], [FEE, FEE], color=INK, lw=2.6, zorder=4, clip_on=False)
    label(ax, 20, FEE, "Ticket price", INK, dx=0, dy=6)
    point(ax, Q_FEE, FEE, "", 0, 0)
    pointer(ax, f"Deadweight\nloss {money(DWL_FEE)}", (1010, 0.9), (960, 6.6))
    save(fig, "lights-ticket.svg")


if __name__ == "__main__":
    print(f"strawberry farm: A = {Q_A} boxes, B = {Q_B}; MEC {money(mec(Q_A))} at A, {money(mec(Q_B))} at B; "
          f"total external cost {money(EC_A)} at A, {money(EC_B)} at B; tax {money(TAX)}; "
          f"profit {money(PROFIT_A)} at A, {money(PROFIT_CAP)} with a cap, {money(PROFIT_TAX)} with the tax, "
          f"{money(PROFIT_COMP)} with compensation")
    print(f"lights: benefit {money(BENEFIT)}, net {money(BENEFIT - LIGHTS_COST)}; {money(FEE)} ticket: "
          f"{Q_FEE} families, revenue {money(FEE * Q_FEE)}, DWL {money(DWL_FEE)}")
    for draw in (fig_farm_mec, fig_farm_ab, fig_lights_benefit, fig_lights_ticket):
        draw()
