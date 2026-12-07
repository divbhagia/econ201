"""
Plotting grids for Worksheet 25, the fill-in sheet for Lecture 25 (Review and
Synthesis I). Run from the course root:

    python3 slides/figures/make_worksheet25.py

The worksheet follows the deck's questions on the same example, Christmas
trees in a small town, with every number taken from
slides/figures/make_lecture25.py (imported here, so the two cannot drift):

  figures/lot-grid.pdf     Pine Hollow, the only lot: demand, MR, and MC ($30),
                           nothing marked, for students to mark E and shade
                           CS, PS, and the DWL
  figures/trees-grid.pdf   the town with many lots: demand and supply, nothing
                           marked, drawn twice on the sheet (equilibrium and
                           the demand shift; the tax and the ceiling)

Gridlines every 20 trees and every $10, so every value a question asks for is
on a gridline. Drawn at 8.2 by 5.6 inches with 20 point labels; thick curves on
light gridlines so the curves stand out when printed (Div, 2026-12-07).
"""
import importlib.util
import os
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

matplotlib.use("Agg")

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("l25", ROOT / "slides" / "figures" / "make_lecture25.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)          # runs every assert in the deck's script

WS = ROOT / "worksheets" / "figures"
SCRATCH = Path(os.environ["FIG_PREVIEW_DIR"]) if os.environ.get("FIG_PREVIEW_DIR") else None
SIZE = (8.2, 5.6)
FONT = 20
plt.rcParams.update({"font.size": FONT})


def save(fig, name):
    WS.mkdir(parents=True, exist_ok=True)
    out = WS / name
    fig.savefig(out, format="pdf")
    if SCRATCH:
        fig.savefig(SCRATCH / f"{out.stem}.png", format="png", dpi=110)
    plt.close(fig)
    print(f"wrote {out.relative_to(ROOT)}")


def grid():
    fig, ax = plt.subplots(figsize=SIZE, dpi=100)
    ax.set_xlim(0, 190)
    ax.set_ylim(0, 95)
    ax.set_xticks(range(0, 181, 20))
    ax.set_yticks(range(0, 91, 10))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"${y:.0f}"))
    ax.grid(color="#d4d4d4", lw=0.9, zorder=0)
    ax.set_axisbelow("line")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(length=4, width=1, labelsize=FONT - 2)
    ax.set_xlabel("Q (trees a week)", fontsize=FONT, labelpad=6)
    ax.set_ylabel("P (dollars a tree)", fontsize=FONT, labelpad=6)
    fig.subplots_adjust(left=0.12, right=0.97, top=0.97, bottom=0.14)
    return fig, ax


def tag(ax, x, y, text, color, ha="left", va="bottom"):
    ax.text(x, y, text, color=color, fontsize=FONT, fontweight="bold", ha=ha, va=va, zorder=8)


def fig_lot():
    fig, ax = grid()
    ax.plot([0, 180], [90, 0], color=L.DEMAND, lw=4, zorder=5)
    ax.plot([0, 90], [90, 0], color=L.DEMAND, lw=3.4, ls=(0, (6, 3)), zorder=5)
    ax.plot([0, 186], [float(L.MC), float(L.MC)], color=L.COST, lw=4, zorder=5)
    tag(ax, 100, 42, "Demand", L.DEMAND)
    tag(ax, 80, 12, "MR", L.DEMAND)
    tag(ax, 186, 32, "MC", L.COST, ha="right")
    save(fig, "lot-grid.pdf")


def fig_trees():
    fig, ax = grid()
    ax.plot([0, 180], [90, 0], color=L.DEMAND, lw=4, zorder=5)
    ax.plot([0, 180], [30, float(L.p_sup(180))], color=L.COST, lw=4, zorder=5)
    tag(ax, 142, 22, "Demand", L.DEMAND)
    tag(ax, 150, float(L.p_sup(150)) - 4, "Supply", L.COST, va="top")
    save(fig, "trees-grid.pdf")


if __name__ == "__main__":
    fig_lot()
    fig_trees()
