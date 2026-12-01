"""Figures and numbers for practice 23 (CORE 10.6 and 10.7): a city museum.

Run from the econ201 root:  python3 slides/figures/make_practice23.py

Problem 1 follows a hypothetical city museum, in the spirit of the
Metropolitan Museum of Art in New York: it asked for a suggested donation for
decades, the share of visitors paying the full amount fell from 63 percent in
2004 to 17 percent, and in 2018 it made the $25 ticket required for visitors
from outside New York State (the Met's press release of January 4, 2018).

Demand is each person's willingness to pay for a visit: a straight line from
$10 to $0 at 5,000 visitors a week. One more visitor costs nothing. The museum
costs $9,000 a week to run. With a suggested donation nobody is turned away,
all 5,000 visit, and people free-ride. With a required $4 ticket 3,000 visit
and 2,000 who value a visit are kept out.

This is the lecture's park (CORE's radio model, Figures 10.7 and 10.8) with
different numbers. Every number the practice page quotes is computed and
printed here.

  museum-grid.svg      demand and MC = 0 on a plotting grid
  museum-benefit.svg   everyone visits: the benefit to visitors, shaded
  museum-ticket.svg    the $4 ticket, the visitors, and the revenue
  museum-loss.svg      benefit to visitors, revenue, and the deadweight loss

With FIG_PREVIEW_DIR set, a PNG of each figure is also written there.
"""

import glob as _glob
import os
import sys
from dataclasses import dataclass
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
PLOT_GRID = "#c6c6c6"
RULE = "#595a5b"
DEMAND = "#0072B2"
COST = "#8f4100"            # marginal cost
CS_AREA = "#d2e7f5"         # benefit to users
REV_AREA = "#fae2cc"        # the firm's revenue
LOST = "#b8b8b8"            # deadweight loss
SIZE = (8.8, 6.0)           # the same as the other practice pages' figures
FONT = 20                   # shown at 600px: ticks 12pt, labels 14pt
DASH = (0, (4, 3))

plt.rcParams.update({
    "font.family": ["Lato", "Fira Sans", "sans-serif"], "font.size": FONT,
    "svg.fonttype": "path", "pdf.fonttype": 42, "axes.edgecolor": RULE,
    "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
})


@dataclass(frozen=True)
class Good:
    p_top: int              # willingness to pay of the keenest user
    q_all: int              # users at a price of zero
    x_max: int              # last ticks; the axes run a little past them
    y_max: int
    xlabel: str
    ylabel: str
    cost: int               # what the good costs to provide

    def wtp(self, q):
        return self.p_top - F(self.p_top, self.q_all) * q

    def users(self, p):
        return (self.p_top - p) * F(self.q_all, self.p_top)

    def benefit(self, p=0):
        """Benefit to the users at price p, net of what they pay: a triangle."""
        return F(1, 2) * self.users(p) * (self.p_top - p)

    def revenue(self, p):
        return p * self.users(p)

    def loss(self, p):
        """Deadweight loss at price p: the triangle of users who are kept out."""
        return F(1, 2) * (self.q_all - self.users(p)) * p


MUSEUM = Good(p_top=10, q_all=5000, x_max=6000, y_max=12,
               xlabel="Q (visitors a week)", ylabel="Dollars a visit", cost=9000)
TICKET = 4


def money(x):
    return f"${float(x):,.0f}"


def save(fig, out: Path) -> None:
    fig.savefig(out, format="svg")
    if SCRATCH:
        fig.savefig(SCRATCH / f"{out.stem}.png", format="png", dpi=110)
    plt.close(fig)
    print(f"wrote {out.relative_to(ROOT)}")


def axes(g: Good):
    fig, ax = plt.subplots(figsize=SIZE, dpi=100)
    ax.set_xlim(0, g.x_max * 1.05)
    ax.set_ylim(0, g.y_max * 1.05)
    ax.set_xticks(range(0, g.x_max + 1, 1000))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax.set_yticks(range(0, g.y_max + 1, 2))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"${y:,.0f}"))
    ax.grid(color=PLOT_GRID, lw=1, zorder=0)
    ax.set_axisbelow("line")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(length=0, pad=7, labelsize=FONT - 3)
    ax.set_xlabel(g.xlabel, fontsize=FONT, labelpad=6)
    ax.set_ylabel(g.ylabel, fontsize=FONT, labelpad=6)
    fig.subplots_adjust(left=0.13, right=0.97, top=0.97, bottom=0.15)
    return fig, ax


def tag(ax, x, y, text, color=INK, ha="left", va="center", font=FONT):
    ax.text(float(x), float(y), text, color=color, fontsize=font, fontweight="bold", ha=ha, va=va,
            linespacing=1.15, zorder=8)


def area(ax, corners, color):
    """A shaded polygon, drawn under the grid."""
    xs, ys = zip(*[(float(x), float(y)) for x, y in corners])
    ax.fill(xs, ys, color=color, lw=0, zorder=1)


def curves(ax, g: Good):
    """The demand line and the marginal cost of one more user, which is zero."""
    x_end = g.x_max * 1.05
    ax.plot([0, g.q_all], [g.p_top, 0], color=DEMAND, lw=3, solid_capstyle="round", zorder=5)
    q = F(g.q_all, 4)
    tag(ax, q + g.x_max * F(3, 100), g.wtp(q) + g.y_max * F(3, 100), "Demand", DEMAND, va="bottom")
    ax.plot([0, x_end], [0, 0], color=COST, lw=6, solid_capstyle="butt", zorder=6, clip_on=False)
    tag(ax, x_end, g.y_max * F(5, 100), "MC = 0", COST, ha="right", va="bottom")


def point(ax, q, p):
    ax.plot(float(q), float(p), marker="o", ms=8, color=INK, zorder=9, clip_on=False)


def pointer(ax, text, at, frm, ha="left"):
    """A label set in open space, with a thin arrow to the area it names."""
    ax.annotate(text, xy=at, xytext=frm, fontsize=FONT - 2, fontweight="bold", color=INK, ha=ha,
                va="center", linespacing=1.15, zorder=9,
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.4, shrinkA=2, shrinkB=0, mutation_scale=14))


def ticket_line(ax, g: Good):
    q = g.users(TICKET)
    ax.plot([0, g.x_max * 1.05], [TICKET, TICKET], color=INK, lw=2, zorder=4)
    tag(ax, g.x_max * 1.05, TICKET + g.y_max * F(2, 100), "Ticket price", ha="right", va="bottom")
    ax.plot([float(q)] * 2, [0, TICKET], color=INK, lw=1.6, ls=DASH, zorder=4)
    point(ax, q, TICKET)
    return q


def fig_grid(out: Path) -> None:
    fig, ax = axes(MUSEUM)
    curves(ax, MUSEUM)
    save(fig, out)


def fig_benefit(out: Path) -> None:
    """Everyone visits: the whole triangle under demand is the benefit to visitors."""
    g = MUSEUM
    fig, ax = axes(g)
    area(ax, [(0, 0), (0, g.p_top), (g.q_all, 0)], CS_AREA)
    curves(ax, g)
    point(ax, g.q_all, 0)
    tag(ax, 1400, 3.0, "Benefit to\nvisitors", ha="center")
    save(fig, out)


def fig_ticket(out: Path) -> None:
    """The $4 ticket: the visitors and the museum's revenue."""
    g = MUSEUM
    fig, ax = axes(g)
    q = g.users(TICKET)
    area(ax, [(0, 0), (0, TICKET), (q, TICKET), (q, 0)], REV_AREA)
    curves(ax, g)
    ticket_line(ax, g)
    tag(ax, float(q) / 2, TICKET / 2, "Revenue", ha="center")
    save(fig, out)


def fig_loss(out: Path) -> None:
    """The $4 ticket: benefit to visitors, revenue, and the deadweight loss."""
    g = MUSEUM
    fig, ax = axes(g)
    q = g.users(TICKET)
    area(ax, [(0, TICKET), (0, g.p_top), (q, TICKET)], CS_AREA)
    area(ax, [(0, 0), (0, TICKET), (q, TICKET), (q, 0)], REV_AREA)
    area(ax, [(q, 0), (q, TICKET), (g.q_all, 0)], LOST)
    curves(ax, g)
    ticket_line(ax, g)
    tag(ax, 850, 5.7, "Benefit to\nvisitors", ha="center")
    tag(ax, float(q) / 2, TICKET / 2, "Revenue", ha="center")
    pointer(ax, "Deadweight\nloss", (3600, 1.3), (4250, 3.0))
    save(fig, out)


def main() -> int:
    g = MUSEUM
    assert (g.wtp(0), g.wtp(g.q_all)) == (10, 0)
    print(f"everyone visits: {g.q_all:,} visitors, benefit {money(g.benefit())}, cost {money(g.cost)}, "
          f"net social benefit {money(g.benefit() - g.cost)}")
    assert (g.benefit(), g.benefit() - g.cost) == (25000, 16000)
    q = g.users(TICKET)
    print(f"ticket ${TICKET}: {float(q):,.0f} visitors, revenue {money(g.revenue(TICKET))}, "
          f"left over {money(g.revenue(TICKET) - g.cost)}, kept out {float(g.q_all - q):,.0f}")
    assert (q, g.revenue(TICKET), g.revenue(TICKET) - g.cost, g.q_all - q) == (3000, 12000, 3000, 2000)
    print(f"benefit to visitors {money(g.benefit(TICKET))}, deadweight loss {money(g.loss(TICKET))}")
    assert (g.benefit(TICKET), g.loss(TICKET)) == (9000, 4000)
    assert g.benefit(TICKET) + g.revenue(TICKET) + g.loss(TICKET) == g.benefit()
    # every value read off the graph sits on a labelled tick
    assert g.q_all % 1000 == 0 and g.p_top % 2 == 0 and TICKET % 2 == 0 and q % 1000 == 0

    fig_grid(IMG / "museum-grid.svg")
    fig_benefit(IMG / "museum-benefit.svg")
    fig_ticket(IMG / "museum-ticket.svg")
    fig_loss(IMG / "museum-loss.svg")
    return 0


if __name__ == "__main__":
    sys.exit(main())
