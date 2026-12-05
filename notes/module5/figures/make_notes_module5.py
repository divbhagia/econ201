"""
Numbers and figures for the Module V notes. Run from the course root:

    python3 notes/module5/figures/make_notes_module5.py

One example runs through the whole of the notes: a paper mill upstream of a
town, with straight lines so every area is a dollar amount (Div, 2026-11-18:
set the example up once and use it everywhere). The decks use CORE's banana
island; the notes do not repeat it.

    price $120 a unit                    (Q in units of paper a week)
    MPC rises from $40 by $1 a unit      MSC rises from $40 by $2 a unit
    A = 80 units where P = MPC           B = 40 units where P = MSC

Every figure has a labelled tick every 20 units and every $40, and every value
the notes read off a figure sits on one. Axes are labelled P and Q, with units
in the text. Figures are included at scale 0.6, so the 14 point tick labels
print at 8.4 points.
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
INK, GRID, PRIVATE, SOCIAL, GREEN = "#1a1a1a", "#c8c8c8", "#8f4100", "#0072B2", "#007a59"
EXT_AREA, PROFIT_AREA, GAIN_AREA = "#cdeee3", "#fae2cc", "#d2e7f5"
FONT = 16
TICK = 14
GUIDE = (0, (4, 3))
plt.rcParams.update({"font.family": ["Lato", "Fira Sans", "sans-serif"], "font.size": FONT,
                     "pdf.fonttype": 42, "axes.edgecolor": INK, "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK})

# ------------------------------------------------------------ the numbers
P = 120                        # price of a unit of paper
Q_A, Q_B = 80, 40              # the mill's choice and the Pareto-efficient quantity
X_END, Y_END = 106, 252        # a little past the last ticks, 100 units and $240


def mpc(q):
    return 40 + q


def msc(q):
    return 40 + 2 * q


def mec(q):
    return msc(q) - mpc(q)


def tri(base, height):
    return F(base * height, 2)


assert mpc(Q_A) == P and msc(Q_B) == P                       # A: P = MPC; B: P = MSC
assert (mec(Q_A), mec(Q_B)) == (80, 40)
assert P - mpc(Q_B) == mec(Q_B)                              # at B, one unit less saves what it costs
EXTERNAL_A = tri(Q_A, mec(Q_A))                              # the MEC of every unit up to A
PROFIT_A = tri(Q_A, P - mpc(0))                              # P - MPC on every unit up to A
LOST = tri(Q_A - Q_B, P - mpc(Q_B))                          # the mill's lost profit, A to B
NET = tri(Q_A - Q_B, msc(Q_A) - P)                           # net social gain, A to B
TOWN_GAIN = LOST + NET                                       # the MEC of every unit from B to A
assert TOWN_GAIN == F(mec(Q_B) + mec(Q_A), 2) * (Q_A - Q_B)
POLLUTION_B = tri(Q_B, mec(Q_B))                             # the MEC of every unit up to B
NET_C = tri(Q_B, P - msc(0))                                 # net social gain, C to B
MILL_GAIN = POLLUTION_B + NET_C                              # the mill's profit on the first 40 units
assert MILL_GAIN == F((P - mpc(0)) + (P - mpc(Q_B)), 2) * Q_B
PROFIT_B = PROFIT_A - LOST                                   # the mill's profit at B
assert PROFIT_B == MILL_GAIN
TAX = mec(Q_B)
REVENUE = TAX * Q_B
PAY = 1400                                                   # the example payment, mill holds the right
assert (EXTERNAL_A, PROFIT_A, LOST, NET, TOWN_GAIN) == (3200, 3200, 800, 1600, 2400)
assert (POLLUTION_B, NET_C, MILL_GAIN, PROFIT_B) == (800, 1600, 2400, 2400)
assert EXTERNAL_A - TOWN_GAIN == POLLUTION_B                 # what is left of the pollution cost at B
assert (TAX, P - TAX, REVENUE) == (40, 80, 1600) and P - TAX == mpc(Q_B)
assert LOST < PAY < TOWN_GAIN
# what each side ends up with, in dollars a week: (mill's profit, town's pollution cost
# net of any payment it receives, government revenue)
ENDS = {
    "A": (PROFIT_A, EXTERNAL_A, 0),
    "cap": (PROFIT_B, POLLUTION_B, 0),
    "tax": (PROFIT_B - REVENUE, POLLUTION_B, REVENUE),
    "compensation": (PROFIT_B - POLLUTION_B, POLLUTION_B - POLLUTION_B, 0),
}
assert ENDS == {"A": (3200, 3200, 0), "cap": (2400, 800, 0),
                "tax": (800, 800, 1600), "compensation": (1600, 0, 0)}
# the change against A: (mill, town, government)
CHANGE = {
    "bargaining": (PAY - LOST, TOWN_GAIN - PAY, 0),
    "cap": (-LOST, TOWN_GAIN, 0),
    "tax": (-LOST - REVENUE, TOWN_GAIN, REVENUE),
    "compensation": (-LOST - POLLUTION_B, TOWN_GAIN + POLLUTION_B, 0),
}
assert CHANGE == {"bargaining": (600, 1000, 0), "cap": (-800, 2400, 0),
                  "tax": (-2400, 2400, 1600), "compensation": (-1600, 3200, 0)}
assert all(sum(v) == NET for v in CHANGE.values())          # every route gains society the same
for k in ("cap", "tax", "compensation"):                    # the two tables agree
    assert ENDS[k][0] - ENDS["A"][0] == CHANGE[k][0]
    assert ENDS["A"][1] - ENDS[k][1] == CHANGE[k][1] and ENDS[k][2] == CHANGE[k][2]
for q in (0, Q_B, Q_A):                                     # every value read is on a labelled tick
    assert q % 20 == 0 and mpc(q) % 40 == 0 and msc(q) % 40 == 0
print("paper mill:", dict(external_at_A=EXTERNAL_A, profit_at_A=PROFIT_A, lost_profit=LOST, net_gain=NET,
                          town_gain=TOWN_GAIN, pollution_to_B=POLLUTION_B, mill_gain=MILL_GAIN,
                          tax=TAX, revenue=REVENUE))
print("ends up with:", ENDS)
print("change against A:", CHANGE)

# The last two sections of the notes (Lectures 23 and 24) have no figures, only
# numbers in the text. The decks use a park (36,000 to run, a $6 gate) and cars at
# 8,000/10,000 and 2,000/4,000 (the notes use the same car numbers since 2026-12-04); the practice pages a museum and used laptops.
# A riverside trail in the mill's town: WTP falls from $8 by $1 for every 500
# visitors a week, and the trail costs $6,000 a week to keep up.
TRAIL_TOP, TRAIL_ALL, TRAIL_COST, TRAIL_FEE = 8, 4000, 6000, 2


def trail_visitors(fee):
    return TRAIL_ALL - 500 * fee


TRAIL_BENEFIT = tri(TRAIL_ALL, TRAIL_TOP)                    # all 4,000 visit at a price of zero
TRAIL_PAYING = trail_visitors(TRAIL_FEE)
TRAIL_REVENUE = TRAIL_FEE * TRAIL_PAYING
TRAIL_DWL = tri(TRAIL_ALL - TRAIL_PAYING, TRAIL_FEE)         # the visitors the gate keeps out
assert trail_visitors(TRAIL_TOP) == 0 and trail_visitors(0) == TRAIL_ALL
assert (TRAIL_BENEFIT, TRAIL_BENEFIT - TRAIL_COST) == (16000, 10000)
assert (TRAIL_PAYING, TRAIL_REVENUE, TRAIL_ALL - TRAIL_PAYING, TRAIL_DWL) == (3000, 6000, 1000, 1000)
assert TRAIL_REVENUE == TRAIL_COST                           # the fee just covers the cost
assert tri(TRAIL_PAYING, TRAIL_TOP - TRAIL_FEE) + TRAIL_REVENUE == TRAIL_BENEFIT - TRAIL_DWL
# Used cars: (least the seller accepts, most a buyer pays).
GOOD, LEMON = (8000, 10000), (2000, 4000)


def average_value(share_good):
    return share_good * GOOD[1] + (1 - share_good) * LEMON[1]


assert GOOD[1] - GOOD[0] == 2000 and LEMON[1] - LEMON[0] == 2000   # the gain on each sale
assert average_value(F(1, 2)) == 7000 < GOOD[0]              # half and half: good cars drop out
assert average_value(F(3, 4)) == 8500 >= GOOD[0]
assert average_value(F(2, 3)) == GOOD[0]                     # good cars keep selling while at least two in three are good             # three in four good: every car sells
print("trail:", dict(benefit=TRAIL_BENEFIT, net=TRAIL_BENEFIT - TRAIL_COST, paying=TRAIL_PAYING,
                     revenue=TRAIL_REVENUE, dwl=TRAIL_DWL))
print("used cars:", dict(half=average_value(F(1, 2)), three_quarters=average_value(F(3, 4))))

# ---------------------------------------------------------------- drawing
# Every panel has the same size, in inches, as in the Module IV notes.
PW, PH, LEFT, BOTTOM, TOPROOM = 4.73, 3.3, 0.86, 0.62, 0.6


def style(ax):
    ax.grid(color=GRID, lw=1)
    ax.set_axisbelow("line")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(length=0, labelsize=TICK, pad=3.5)
    ax.set_xlim(0, X_END)
    ax.set_ylim(0, Y_END)
    ax.set_xticks(range(0, 101, 20))
    ax.set_yticks(range(0, 241, 40))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"${y:,.0f}"))
    ax.set_xlabel("Q", fontsize=FONT, labelpad=4)
    ax.annotate("P", xy=(0, 1), xycoords="axes fraction", xytext=(0, 4), textcoords="offset points",
                ha="center", va="bottom", fontsize=FONT)


def single():
    w, h = LEFT + PW + 0.2, BOTTOM + PH + TOPROOM
    fig = plt.figure(figsize=(w, h), dpi=100)
    ax = fig.add_axes([LEFT / w, BOTTOM / h, PW / w, PH / h])
    style(ax)
    return fig, ax


def double():
    gap = 0.9
    w, h = LEFT + 2 * PW + gap + 0.2, BOTTOM + PH + TOPROOM
    fig = plt.figure(figsize=(w, h), dpi=100)
    a1 = fig.add_axes([LEFT / w, BOTTOM / h, PW / w, PH / h])
    a2 = fig.add_axes([(LEFT + PW + gap) / w, BOTTOM / h, PW / w, PH / h])
    style(a1)
    style(a2)
    return fig, (a1, a2)


def title(ax, s):
    ax.set_title(s, fontsize=FONT, fontweight="bold", pad=22)


def tx(ax, x, y, s, color=INK, ha="center", va="center", fs=FONT):
    ax.text(float(x), float(y), s, color=color, ha=ha, va=va, fontsize=fs, fontweight="bold", zorder=8)


def lines(ax, social=True, price_below=False):
    """MPC, MSC and the price line, each named beside its line."""
    ax.plot([0, X_END], [mpc(0), mpc(X_END)], color=PRIVATE, lw=3, solid_capstyle="round", zorder=5)
    tx(ax, 97, mpc(97) + 7, "MPC", PRIVATE, va="bottom")
    if social:
        ax.plot([0, X_END], [msc(0), msc(X_END)], color=SOCIAL, lw=3, solid_capstyle="round", zorder=5)
        tx(ax, 88, msc(88) + 2, "MSC", SOCIAL, ha="right", va="bottom")
    ax.plot([0, X_END], [P, P], color=INK, lw=2, zorder=4)
    if price_below:
        tx(ax, X_END - 1, P - 4, "Price", ha="right", va="top")
    else:
        tx(ax, 3, P + 3, "Price", ha="left", va="bottom")


def fill(ax, pts, color):
    ax.fill([x for x, _ in pts], [y for _, y in pts], color=color, lw=0, zorder=1)


def drop(ax, q, p):
    ax.plot([float(q)] * 2, [0, float(p)], color=INK, lw=1.5, ls=GUIDE, zorder=4)


def across(ax, q, p):
    ax.plot([0, float(q)], [float(p)] * 2, color=INK, lw=1.5, ls=GUIDE, zorder=4)


def dot(ax, q, p, name="", dx=0, dy=0, ha="center", va="center"):
    ax.plot(float(q), float(p), marker="o", ms=8, color=INK, zorder=9, clip_on=False)
    if name:
        ax.annotate(name, xy=(float(q), float(p)), xytext=(dx, dy), textcoords="offset points",
                    ha=ha, va=va, fontsize=FONT, fontweight="bold", zorder=9)


def point_a(ax):
    dot(ax, Q_A, P, "A", dx=8, dy=-6, ha="left", va="top")


def point_b(ax, below=False):
    if below:
        dot(ax, Q_B, P, "B", dx=8, dy=-6, ha="left", va="top")
    else:
        dot(ax, Q_B, P, "B", dx=-6, dy=7, ha="right", va="bottom")


def pointer(ax, text, at, frm, ha="left"):
    """A label in open space, with a thin arrow to the area it names."""
    ax.annotate(text, xy=(float(at[0]), float(at[1])), xytext=(float(frm[0]), float(frm[1])),
                fontsize=FONT - 1, fontweight="bold", color=INK, ha=ha, va="center", zorder=9,
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.4, shrinkA=2, shrinkB=0, mutation_scale=13))


def gap(ax, q, lo, hi, text, side=1):
    """A double-headed arrow just right of q marking a vertical gap, its size on the given side."""
    x = q + 1.6
    ax.annotate("", xy=(x, hi - 1.5), xytext=(x, lo + 1.5), zorder=8,
                arrowprops=dict(arrowstyle="<|-|>", color=GREEN, lw=2.2, shrinkA=0, shrinkB=0, mutation_scale=14))
    tx(ax, x + 1.5 if side > 0 else q - 1.5, (lo + hi) / 2, text, GREEN, ha="left" if side > 0 else "right")


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf", format="pdf", bbox_inches="tight", pad_inches=0.04)
    if SCRATCH:
        fig.savefig(SCRATCH / f"{name}.png", dpi=110, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    print(f"wrote notes/module5/figures/{name}.pdf")


# ---------------------------------------------------------------- figures
# 1. The mill's choice, then the cost to the town.
fig, (a1, a2) = double()
title(a1, "(a) What the mill chooses")
lines(a1, social=False)
drop(a1, Q_A, P)
point_a(a1)
title(a2, "(b) The cost to the town")
fill(a2, [(0, mpc(0)), (Q_A, mpc(Q_A)), (Q_A, msc(Q_A))], EXT_AREA)
lines(a2)
drop(a2, Q_A, P)
point_a(a2)
gap(a2, Q_A, P, msc(Q_A), "$80", side=-1)              # clear of the MPC label
pointer(a2, "Total external\ncost", (58, 128), (6, 200))
save(fig, "mill-costs")

# 1b. The setup of the example: the price, the MPC line and the MSC line, with the two
# crossing points marked, A at 80 units (P = MPC) and B at 40 units (P = MSC).
fig, ax = single()
lines(ax)
drop(ax, Q_A, P)
drop(ax, Q_B, P)
point_a(ax)
point_b(ax)
save(fig, "mill-setup")

# 1c. The cost to the town: the external cost of the 80th unit (at A) and of the 40th
# (at B) as gaps, and the total external cost at A as the shaded area between the lines.
# (A version with the 60th unit's external cost and profit was tried and reverted, 2026-12-04.)
assert (mpc(40), msc(40), mec(40)) == (80, 120, 40) and (mpc(80), msc(80), mec(80)) == (120, 200, 80)
fig, ax = single()
fill(ax, [(0, mpc(0)), (Q_A, mpc(Q_A)), (Q_A, msc(Q_A))], EXT_AREA)
lines(ax)
drop(ax, Q_A, P)
drop(ax, Q_B, mpc(Q_B))
point_a(ax)
point_b(ax)
gap(ax, Q_B, mpc(Q_B), msc(Q_B), "$40", side=-1)
gap(ax, Q_A, P, msc(Q_A), "$80", side=-1)
pointer(ax, "Total external\ncost", (58, 112), (6, 200))
save(fig, "mill-external")

# 2. A and B.
fig, ax = single()
lines(ax)
drop(ax, Q_A, P)
drop(ax, Q_B, P)
across(ax, Q_B, mpc(Q_B))
point_a(ax)
point_b(ax)
dot(ax, Q_B, mpc(Q_B))
gap(ax, Q_B, mpc(Q_B), P, "$40")
save(fig, "mill-efficient")

# 3. Bargaining under each allocation of rights. As on the Lecture 22 slides, areas are
# named in a key (inside each plot, with the dollar amounts), not by arrows. The combined
# area is not marked (Div, 2026-12-04): the text says the two areas together are the most
# the paying side will pay.
from matplotlib.patches import Patch, Polygon

HATCH_COST, HATCH_PROFIT = "#1f7a5f", "#c9742d"
plt.rcParams["hatch.linewidth"] = 1.2


def hatched(ax, pts, color):
    ax.add_patch(Polygon([(float(x), float(y)) for x, y in pts], closed=True, facecolor="none",
                         edgecolor=color, hatch="///", lw=0, zorder=2))


def key(ax, entries):
    """A key inside the plot, top left, one area per line with its dollar amount. It sits
    under the curves (zorder 3), so its white box hides only the grid."""
    handles = [Patch(facecolor=c, edgecolor=(e or c), hatch=h, lw=0.8) for _, c, h, e in entries]
    ax.legend(handles, [t for t, *_ in entries], loc="upper left", bbox_to_anchor=(0.02, 0.99),
              ncol=1, fontsize=TICK, frameon=True, facecolor="white", edgecolor="none", framealpha=1.0,
              handlelength=1.5, handleheight=1.1, handletextpad=0.6, borderaxespad=0.0, borderpad=0.25,
              labelspacing=0.35).set_zorder(3)


def double_keyed():
    """Two panels, as double(); kept separate so the bargaining figure can be sized on its own."""
    gap, top = 0.9, TOPROOM
    w, h = LEFT + 2 * PW + gap + 0.2, BOTTOM + PH + top
    fig = plt.figure(figsize=(w, h), dpi=100)
    a1 = fig.add_axes([LEFT / w, BOTTOM / h, PW / w, PH / h])
    a2 = fig.add_axes([(LEFT + PW + gap) / w, BOTTOM / h, PW / w, PH / h])
    style(a1)
    style(a2)
    return fig, (a1, a2)


fig, (a1, a2) = double_keyed()
a1.set_title("(a) The mill holds the right: from A to B", fontsize=FONT, fontweight="bold", pad=22)
fill(a1, [(Q_B, mpc(Q_B)), (Q_A, P), (Q_B, P)], PROFIT_AREA)
fill(a1, [(Q_B, P), (Q_A, P), (Q_A, msc(Q_A))], GAIN_AREA)
lines(a1, price_below=True)
drop(a1, Q_A, msc(Q_A))
drop(a1, Q_B, P)
point_a(a1)
point_b(a1)
key(a1, [("Mill's lost profit: $800", PROFIT_AREA, None, None), ("Net social gain: $1,600", GAIN_AREA, None, None)])
a2.set_title("(b) The town holds the right: from C to B", fontsize=FONT, fontweight="bold", pad=22)
fill(a2, [(0, mpc(0)), (Q_B, mpc(Q_B)), (Q_B, P)], EXT_AREA)
fill(a2, [(0, msc(0)), (Q_B, P), (0, P)], GAIN_AREA)
lines(a2, price_below=True)
drop(a2, Q_B, P)
point_b(a2, below=True)
dot(a2, 0, P, "C", dx=9, dy=9, ha="left", va="bottom")
key(a2, [("Town's pollution cost: $800", EXT_AREA, None, None), ("Net social gain: $1,600", GAIN_AREA, None, None)])
save(fig, "mill-bargain")

# 4. The starting point and the three government solutions, two by two.
def grid():
    """Four panels, each the same size as every other panel in the notes."""
    gap, vgap = 0.9, 0.35
    w = LEFT + 2 * PW + gap + 0.2
    row = BOTTOM + PH + TOPROOM
    h = 2 * row + vgap
    fig = plt.figure(figsize=(w, h), dpi=100)
    axs = []
    for r in (1, 0):                                   # top row first
        y0 = (r * (row + vgap) + BOTTOM) / h
        for c in (0, 1):
            ax = fig.add_axes([(LEFT + c * (PW + gap)) / w, y0, PW / w, PH / h])
            style(ax)
            axs.append(ax)
    return fig, axs


# Each panel shows the same two things, the mill's profit and the external cost the town
# bears, so the four can be compared, with the amounts in a key (as on the Lecture 22
# slides). The external cost overlaps the profit, so it is hatched.
TAX_AREA, HATCH_TAX = "#cbbbe6", "#6b4fa8"
PROFIT_B_TAX = tri(Q_B, (P - TAX) - mpc(0))                  # what the mill keeps under the tax
PROFIT_B_COMP = tri(Q_B, P - msc(0))                         # and after paying compensation
assert (PROFIT_A, EXTERNAL_A) == (3200, 3200) and (PROFIT_B, POLLUTION_B) == (2400, 800)
assert (PROFIT_B_TAX, REVENUE, PROFIT_B_COMP) == (800, 1600, 1600)
assert PROFIT_B_TAX == ENDS["tax"][0] and PROFIT_B_COMP == ENDS["compensation"][0]

fig, (a1, a2, a3, a4) = grid()
title(a1, "(a) No policy: the mill at A")
fill(a1, [(0, mpc(0)), (Q_A, P), (0, P)], PROFIT_AREA)
hatched(a1, [(0, mpc(0)), (Q_A, mpc(Q_A)), (Q_A, msc(Q_A))], HATCH_COST)
lines(a1, price_below=True)
drop(a1, Q_A, msc(Q_A))
point_a(a1)
key(a1, [("Mill's profit: $3,200", PROFIT_AREA, None, None), ("External cost: $3,200", "none", "///", HATCH_COST)])

title(a2, "(b) A cap at 40 units")
fill(a2, [(0, mpc(0)), (Q_B, mpc(Q_B)), (Q_B, P), (0, P)], PROFIT_AREA)
hatched(a2, [(0, mpc(0)), (Q_B, mpc(Q_B)), (Q_B, msc(Q_B))], HATCH_COST)
lines(a2, price_below=True)
a2.plot([Q_B, Q_B], [0, 168], color=GREEN, lw=4, solid_capstyle="butt", zorder=6)
tx(a2, Q_B + 2, 160, "Cap", GREEN, ha="left", va="center")
point_b(a2, below=True)
key(a2, [("Mill's profit: $2,400", PROFIT_AREA, None, None), ("External cost: $800", "none", "///", HATCH_COST)])

title(a3, "(c) A tax of $40 a unit")
fill(a3, [(0, mpc(0)), (Q_B, P - TAX), (0, P - TAX)], PROFIT_AREA)
fill(a3, [(0, P - TAX), (Q_B, P - TAX), (Q_B, P), (0, P)], TAX_AREA)
hatched(a3, [(0, mpc(0)), (Q_B, mpc(Q_B)), (Q_B, msc(Q_B))], HATCH_COST)
lines(a3, price_below=True)
a3.plot([0, X_END], [P - TAX] * 2, color=INK, lw=2, ls=(0, (6, 3)), zorder=4)
tx(a3, 62, P - TAX - 4, "After-tax price", ha="left", va="top", fs=FONT - 1)
drop(a3, Q_B, P)
point_b(a3, below=True)
dot(a3, Q_B, P - TAX)
key(a3, [("Mill's profit: $800", PROFIT_AREA, None, None), ("Tax paid: $1,600", TAX_AREA, None, None),
         ("External cost: $800", "none", "///", HATCH_COST)])

title(a4, "(d) Compensation")
fill(a4, [(0, msc(0)), (Q_B, P), (0, P)], PROFIT_AREA)
fill(a4, [(0, mpc(0)), (Q_B, mpc(Q_B)), (Q_B, msc(Q_B))], EXT_AREA)
lines(a4, price_below=True)
drop(a4, Q_B, P)
point_b(a4, below=True)
key(a4, [("Mill's profit: $1,600", PROFIT_AREA, None, None), ("Compensation paid: $800", EXT_AREA, None, None)])
save(fig, "mill-policies")

# 5. The riverside trail, a public good: open to everyone, and with a gate. Its own
# axes: a labelled tick every 1,000 visitors and every $2, a little past 5,000 and $10.
DWL_AREA = "#b8b8b8"
for q, p in ((TRAIL_ALL, 0), (TRAIL_PAYING, TRAIL_FEE), (0, TRAIL_TOP)):
    assert q % 1000 == 0 and p % 2 == 0                     # every value read is on a labelled tick


def trail_axes(ax, name):
    title(ax, name)
    ax.set_xlim(0, 5300)
    ax.set_ylim(0, 10.6)
    ax.set_xticks(range(0, 5001, 1000))
    ax.set_yticks(range(0, 11, 2))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax.plot([0, TRAIL_ALL], [TRAIL_TOP, 0], color=SOCIAL, lw=3, solid_capstyle="round", zorder=5)
    tx(ax, 1500, 5.5, "Demand", SOCIAL, ha="left", va="bottom")
    ax.plot([0, 5300], [0, 0], color=PRIVATE, lw=6, solid_capstyle="butt", zorder=6, clip_on=False)
    tx(ax, 5250, 0.45, "MC = 0", PRIVATE, ha="right", va="bottom")


fig, (a1, a2) = double()
trail_axes(a1, "(a) Open to everyone")
fill(a1, [(0, 0), (0, TRAIL_TOP), (TRAIL_ALL, 0)], GAIN_AREA)
tx(a1, 1150, 2.4, "Benefit to\nvisitors")
a1.plot(TRAIL_ALL, 0, marker="o", ms=8, color=INK, zorder=9, clip_on=False)
trail_axes(a2, "(b) With a $2 entry fee")
fill(a2, [(0, TRAIL_FEE), (0, TRAIL_TOP), (TRAIL_PAYING, TRAIL_FEE)], GAIN_AREA)
fill(a2, [(0, 0), (TRAIL_PAYING, 0), (TRAIL_PAYING, TRAIL_FEE), (0, TRAIL_FEE)], PROFIT_AREA)
fill(a2, [(TRAIL_PAYING, 0), (TRAIL_PAYING, TRAIL_FEE), (TRAIL_ALL, 0)], DWL_AREA)
a2.plot([0, 5300], [TRAIL_FEE] * 2, color=INK, lw=2, zorder=4)
tx(a2, 5250, TRAIL_FEE + 0.2, "Entry fee", ha="right", va="bottom")
a2.plot([TRAIL_PAYING] * 2, [0, TRAIL_FEE], color=INK, lw=1.5, ls=GUIDE, zorder=4)
a2.plot(TRAIL_PAYING, TRAIL_FEE, marker="o", ms=8, color=INK, zorder=9)
tx(a2, 800, 3.6, "Benefit to\nvisitors")
tx(a2, 1500, 1.0, "Revenue")
a2.annotate("Deadweight\nloss", xy=(3280, 0.65), xytext=(3500, 5.2), fontsize=FONT - 1, fontweight="bold",
            color=INK, ha="left", va="center", zorder=9,
            arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.4, shrinkA=2, shrinkB=0, mutation_scale=13))
save(fig, "trail")

# 6. The public park from Lecture 23, with the deck's numbers (Div, 2026-12-04: use the
# class example in the notes): willingness to pay falls from $15 to zero at 10,000
# visitors, the park costs $36,000 to run, and a gate charges $6. Areas are named in a
# key with their amounts. The riverside trail above is still used by the study guide.
PARK_TOP, PARK_ALL, PARK_COST, PARK_FEE = 15, 10000, 36000, 6
PARK_PAYING = PARK_ALL - PARK_ALL * PARK_FEE // PARK_TOP
PARK_BENEFIT = tri(PARK_ALL, PARK_TOP)
PARK_BENEFIT_FEE = tri(PARK_PAYING, PARK_TOP - PARK_FEE)
PARK_REVENUE = PARK_FEE * PARK_PAYING
PARK_DWL = tri(PARK_ALL - PARK_PAYING, PARK_FEE)
assert (PARK_PAYING, PARK_BENEFIT, PARK_BENEFIT - PARK_COST) == (6000, 75000, 39000)
assert (PARK_BENEFIT_FEE, PARK_REVENUE, PARK_DWL) == (27000, 36000, 12000) and PARK_REVENUE == PARK_COST
for q, v in ((PARK_ALL, 0), (PARK_PAYING, PARK_FEE), (0, PARK_TOP)):
    assert q % 2000 == 0 and v % 3 == 0                     # every value read is on a labelled tick
print("park:", dict(benefit=PARK_BENEFIT, net=PARK_BENEFIT - PARK_COST, paying=PARK_PAYING,
                    revenue=PARK_REVENUE, dwl=PARK_DWL))


def park_axes(ax, name):
    title(ax, name)
    ax.set_xlim(0, 12700)
    ax.set_ylim(0, 16)
    ax.set_xticks(range(0, 12001, 2000))
    ax.set_yticks(range(0, 16, 3))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax.plot([0, PARK_ALL], [PARK_TOP, 0], color=SOCIAL, lw=3, solid_capstyle="round", zorder=5)
    tx(ax, 2600, 11.6, "Demand", SOCIAL, ha="left", va="bottom")
    ax.plot([0, 12700], [0, 0], color=PRIVATE, lw=6, solid_capstyle="butt", zorder=6, clip_on=False)
    tx(ax, 12600, 0.7, "MC = 0", PRIVATE, ha="right", va="bottom")


def park_key(ax, entries):
    handles = [Patch(facecolor=c, edgecolor=c, lw=0.8) for _, c in entries]
    ax.legend(handles, [t for t, _ in entries], loc="upper right", bbox_to_anchor=(0.99, 0.99),
              ncol=1, fontsize=TICK, frameon=True, facecolor="white", edgecolor="none", framealpha=1.0,
              handlelength=1.5, handleheight=1.1, handletextpad=0.6, borderaxespad=0.0, borderpad=0.25,
              labelspacing=0.35).set_zorder(3)


fig, (a1, a2) = double()
park_axes(a1, "(a) Open to everyone")
fill(a1, [(0, 0), (0, PARK_TOP), (PARK_ALL, 0)], GAIN_AREA)
a1.plot(PARK_ALL, 0, marker="o", ms=8, color=INK, zorder=9, clip_on=False)
park_key(a1, [("Benefit to visitors: $75,000", GAIN_AREA)])
park_axes(a2, "(b) With a $6 entry fee")
fill(a2, [(0, PARK_FEE), (0, PARK_TOP), (PARK_PAYING, PARK_FEE)], GAIN_AREA)
fill(a2, [(0, 0), (PARK_PAYING, 0), (PARK_PAYING, PARK_FEE), (0, PARK_FEE)], PROFIT_AREA)
fill(a2, [(PARK_PAYING, 0), (PARK_PAYING, PARK_FEE), (PARK_ALL, 0)], DWL_AREA)
a2.plot([0, 12700], [PARK_FEE] * 2, color=INK, lw=2, zorder=4)
tx(a2, 12600, PARK_FEE + 0.3, "Entry fee", ha="right", va="bottom")
a2.plot([PARK_PAYING] * 2, [0, PARK_FEE], color=INK, lw=1.5, ls=GUIDE, zorder=4)
a2.plot(PARK_PAYING, PARK_FEE, marker="o", ms=8, color=INK, zorder=9)
park_key(a2, [("Benefit to visitors: $27,000", GAIN_AREA), ("Revenue: $36,000", PROFIT_AREA),
              ("Deadweight loss: $12,000", DWL_AREA)])
save(fig, "park")
