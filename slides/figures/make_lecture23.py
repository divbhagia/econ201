"""
Numbers and figures for Lecture 23: public goods (CORE 10.6 and 10.7).

Run from the course root:

    python3 slides/figures/make_lecture23.py

An uncrowded public park, with the numbers of CORE's radio model (Figures
10.7 and 10.8): Div dropped the radio programme on 2026-11-30 and kept the
argument. Q is in thousand visitors, willingness to pay in dollars:

    demand        a straight line: $15 at zero, $9 at 4,000, $0 at 10,000
    marginal cost zero for every visitor; the park costs C to provide
    E             10,000 visitors at a price of zero; benefit to visitors
                  $75,000, so the net social benefit is $75,000 - C
    price of $6   6,000 visitors, revenue $36,000, benefit to visitors
                  $27,000, social benefit $63,000, deadweight loss $12,000

CORE gives no equation for the demand curve, so the slides quote only the
values CORE reads off its figure and table. The rows printed here are checked
against CORE's net social benefit and profit columns.

Output, in slides/img/:
  park-demand.svg   free entry: demand, zero marginal cost, and the benefit to visitors
  park-price.svg    an entry price of $6: benefit to visitors, revenue, deadweight loss
"""

import glob as _glob
import os
import sys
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
COST = "#8f4100"            # marginal cost
CS_AREA = "#d2e7f5"         # benefit to visitors
REV_AREA = "#fae2cc"        # the provider's revenue
LOST = "#b8b8b8"            # deadweight loss
SIDE = (8.8, 6.0)
FONT = 26
DASH = (0, (4, 3))

plt.rcParams.update({
    "font.family": ["Lato", "Fira Sans", "sans-serif"], "font.size": FONT,
    "svg.fonttype": "path", "pdf.fonttype": 42, "axes.edgecolor": RULE,
    "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
})

Q_E = 10                    # thousand visitors at a price of zero
P_TOP = 15                  # willingness to pay of the keenest visitor
X_MAX, Y_MAX = 12, 15       # last ticks; the axes run a little past them
X_END = 12.8
PRICE = 6                   # the price on the excludability slide
PRICES = (F(0), F(6), F(15, 2), F(21, 2))       # CORE's Figure 10.8


def wtp(q):
    """Willingness to pay of the q-thousandth visitor."""
    return P_TOP - F(P_TOP, Q_E) * q


def visitors(p):
    """Thousand visitors at price p."""
    return (P_TOP - p) * F(Q_E, P_TOP)


def row(p):
    """One row of CORE's table, in dollars."""
    q = visitors(p) * 1000
    revenue = p * q
    benefit = F(1, 2) * q * (P_TOP - p)
    return dict(price=p, visitors=q, revenue=revenue, benefit=benefit, social=revenue + benefit)


def money(x):
    return f"${float(x):,.0f}"


def save(fig, out: Path) -> None:
    fig.savefig(out, format="svg")
    if SCRATCH:
        fig.savefig(SCRATCH / f"{out.stem}.png", format="png", dpi=110)
    plt.close(fig)
    print(f"wrote {out.relative_to(ROOT)}")


def axes():
    fig, ax = plt.subplots(figsize=SIDE, dpi=100)
    ax.set_xlim(0, X_END)
    ax.set_ylim(0, Y_MAX * 1.07)
    ax.set_xticks(range(0, X_MAX + 1, 2))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x * 1000:,.0f}"))
    ax.set_yticks(range(0, Y_MAX + 1, 3))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: money(y)))
    ax.grid(color=GRID, lw=1, zorder=0)
    ax.set_axisbelow("line")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(length=0, pad=8, labelsize=FONT - 4)
    ax.set_xlabel("Q (visitors)", fontsize=FONT - 2, labelpad=8)
    ax.set_ylabel("Dollars a visitor", fontsize=FONT - 2, labelpad=8)
    fig.subplots_adjust(left=0.14, right=0.955, top=0.97, bottom=0.16)
    return fig, ax


def label(ax, x, y, text, color, dx, dy, ha="left", va="bottom", fs=FONT):
    ax.annotate(text, xy=(float(x), float(y)), xytext=(dx, dy), textcoords="offset points",
                ha=ha, va=va, fontsize=fs, color=color, fontweight="bold", zorder=8)


def area(ax, corners, color):
    """A shaded polygon, drawn under the grid."""
    xs, ys = zip(*[(float(x), float(y)) for x, y in corners])
    ax.fill(xs, ys, color=color, lw=0, zorder=1)


def guides(ax, q, p):
    """Dashed lines from a point on the demand curve to both axes."""
    ax.plot([float(q), float(q)], [0, float(p)], color=INK, lw=2.2, ls=DASH, zorder=4)
    ax.plot([0, float(q)], [float(p), float(p)], color=INK, lw=2.2, ls=DASH, zorder=4)


def point(ax, q, p, text="", dx=0, dy=14, ha="center", va="bottom"):
    ax.plot(float(q), float(p), marker="o", ms=12, color=INK, zorder=9, clip_on=False)
    if text:
        label(ax, q, p, text, INK, dx, dy, ha=ha, va=va)


def pointer(ax, text, at, frm, ha="left"):
    """A label set in open space, with a thin arrow to the area it names."""
    ax.annotate(text, xy=(float(at[0]), float(at[1])), xytext=(float(frm[0]), float(frm[1])),
                fontsize=FONT - 4, fontweight="bold", color=INK, ha=ha, va="center", zorder=9,
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, shrinkA=2, shrinkB=0, mutation_scale=16))


def inside(ax, x, y, text):
    """A label set inside the area it names."""
    ax.text(x, y, text, fontsize=FONT - 4, fontweight="bold", color=INK, ha="center", va="center",
            linespacing=1.2, zorder=9)


def curves(ax):
    """The demand curve and the marginal cost of another visitor, which is zero."""
    ax.plot([0, Q_E], [P_TOP, 0], color=DEMAND, lw=4, solid_capstyle="round", zorder=5)
    label(ax, 2, wtp(2), "Demand", DEMAND, 10, 4)
    ax.plot([0, X_END], [0, 0], color=COST, lw=7, solid_capstyle="butt", zorder=6, clip_on=False)
    label(ax, X_END, 0, "MC = 0", COST, -4, 10, ha="right")


def fig_demand(out: Path) -> None:
    """Free entry, paid for by taxes: everyone who values the park uses it."""
    fig, ax = axes()
    area(ax, [(0, 0), (0, P_TOP), (Q_E, 0)], CS_AREA)
    curves(ax)
    point(ax, Q_E, 0)
    # The area is the benefit to visitors; the net social benefit is this
    # minus the cost of the park, which the slide states (Div, lecture 23).
    inside(ax, 2.7, 4.2, f"Benefit to visitors\n{money(row(F(0))['benefit'])}")
    save(fig, out)


def fig_price(out: Path) -> None:
    """An entry fee of $6 covers the cost and shuts out 4,000 people who value the park."""
    fig, ax = axes()
    q = visitors(PRICE)
    r = row(F(PRICE))
    area(ax, [(0, PRICE), (0, P_TOP), (q, PRICE)], CS_AREA)
    area(ax, [(0, 0), (0, PRICE), (q, PRICE), (q, 0)], REV_AREA)
    area(ax, [(q, 0), (q, PRICE), (Q_E, 0)], LOST)
    curves(ax)
    ax.plot([0, X_END], [PRICE, PRICE], color=INK, lw=2.6, zorder=4)
    label(ax, X_END, PRICE, "Entry fee", INK, -4, 6, ha="right")
    ax.plot([float(q)] * 2, [0, PRICE], color=INK, lw=2.2, ls=DASH, zorder=4)
    point(ax, q, PRICE)
    inside(ax, 1.75, 8.3, f"Benefit to\nvisitors\n{money(r['benefit'])}")
    inside(ax, 3, 3, f"Revenue\n{money(r['revenue'])}")
    lost = row(F(0))["social"] - r["social"]
    pointer(ax, f"Deadweight\nloss {money(lost)}", (7.5, 1.7), (8.9, 3.9))
    save(fig, out)


def main() -> int:
    assert (wtp(0), wtp(4), wtp(Q_E)) == (15, 9, 0)
    assert [visitors(p) * 1000 for p in PRICES] == [10000, 6000, 5000, 3000]
    rows = [row(p) for p in PRICES]
    # CORE's Figure 10.8: net social benefit and profit, for C = 40,000 and C = 30,000.
    core = {0: (35000, -40000, 45000, -30000), 6: (23000, -4000, 33000, 6000),
            F(15, 2): (16250, -2500, 26250, 7500), F(21, 2): (-1750, -8500, 8250, 1500)}
    print("price  visitors  revenue  benefit to visitors  social benefit  profit C=40,000  profit C=30,000")
    for r in rows:
        nsb40, pr40, nsb30, pr30 = core[r["price"]]
        assert (r["social"] - 40000, r["revenue"] - 40000) == (nsb40, pr40)
        assert (r["social"] - 30000, r["revenue"] - 30000) == (nsb30, pr30)
        print(f"{float(r['price']):>5.2f}  {float(r['visitors']):>9,.0f}  {float(r['revenue']):>7,.0f}  "
              f"{float(r['benefit']):>20,.0f}  {float(r['social']):>14,.0f}  {pr40:>15,}  {pr30:>15,}")
    assert rows[0]["social"] == 75000 and rows[0]["benefit"] == 75000
    assert (rows[1]["revenue"], rows[1]["benefit"], rows[1]["social"]) == (36000, 27000, 63000)
    print(f"deadweight loss at ${PRICE}: {money(rows[0]['social'] - rows[1]['social'])}")
    print(f"net social benefit at a price of zero if C = 40,000: {money(rows[0]['social'] - 40000)}")
    cost = 36000                                  # the park's cost on the slides (ours, not CORE's)
    assert rows[1]["revenue"] == cost and F(cost, Q_E * 1000) == F(18, 5)
    print(f"cost {money(cost)}: fee ${PRICE} raises {money(rows[1]['revenue'])}; tax per resident ${float(F(cost, Q_E * 1000)):.2f}")
    print(f"net social benefit: taxes {money(rows[0]['social'] - cost)}, fee {money(rows[1]['social'] - cost)}")
    fig_demand(IMG / "park-demand.svg")
    fig_price(IMG / "park-price.svg")
    return 0


if __name__ == "__main__":
    sys.exit(main())
