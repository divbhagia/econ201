"""
Reference graphs for the final exam help sheet (exams/final/final-help-sheet.tex).
Run from the course root:

    python3 exams/final/figures/make_help_sheet.py

Two graphs, one for each kind of market the surplus formulas cover, drawn in the
study guide's colours (demand blue, MC and supply rust, CS blue, PS orange, DWL
grey). The axes carry the symbols the formulas use, not numbers:

  help-setter.pdf   a firm that sets its price: demand, MR, MC; CS, PS, DWL
                    (P0, P*, MC on the price axis; Q*, Q_F on the quantity axis)
  help-market.pdf   a competitive market: demand and supply crossing at the
                    equilibrium; CS and PS (P0, P*, P_S; Q*)

Both are drawn at 4.6 by 3.4 inches with 15 point labels and printed at about
3.4 inches wide, so the labels print near 11 points.
"""
import glob as _glob
import os
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager

matplotlib.use("Agg")
for f in Path.home().glob("Library/Fonts/FiraSans-*.otf"):
    font_manager.fontManager.addfont(str(f))
for pat in ("/usr/local/texlive/*/texmf-dist/fonts/truetype/typoland/lato/*.ttf",
            str(Path.home() / "Library/Fonts/Lato-*.ttf")):
    for f in _glob.glob(pat):
        font_manager.fontManager.addfont(f)

OUT = Path(__file__).resolve().parent
SCRATCH = Path(os.environ["FIG_PREVIEW_DIR"]) if os.environ.get("FIG_PREVIEW_DIR") else None
INK, DEMAND, COST = "#1a1a1a", "#0072B2", "#8f4100"
CS_AREA, PS_AREA, DWL_AREA = "#d2e7f5", "#fae2cc", "#d0d0d0"
FONT = 15
plt.rcParams.update({"font.family": ["Lato", "Fira Sans", "sans-serif"], "font.size": FONT,
                     "pdf.fonttype": 42, "axes.edgecolor": INK, "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK, "mathtext.fontset": "custom",
                     "mathtext.rm": "Lato", "mathtext.it": "Lato:italic", "mathtext.default": "it"})

# demand P = 100 - 2Q in both; the firm's MC is 20, the market's supply P = 20 + 2Q
A, B, MC = 100, 2, 20
Q_STAR, P_STAR, Q_F = (A - MC) / (2 * B), A - B * (A - MC) / (2 * B), (A - MC) / B
assert (Q_STAR, P_STAR, Q_F) == (20, 60, 40)
Q_EQ = (A - MC) / (2 * B)            # demand meets supply 20 + 2Q
P_EQ = A - B * Q_EQ
assert (Q_EQ, P_EQ) == (20, 60)


def base(xticks, xlabels, yticks, ylabels):
    fig, ax = plt.subplots(figsize=(4.6, 3.4), dpi=100)
    fig.subplots_adjust(left=0.19, right=0.97, top=0.96, bottom=0.2)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_xlim(0, 52)
    ax.set_ylim(0, 108)
    ax.set_xticks(xticks)
    ax.set_xticklabels(xlabels)
    ax.set_yticks(yticks)
    ax.set_yticklabels(ylabels)
    ax.tick_params(length=5, width=1, labelsize=FONT)
    ax.set_xlabel("Quantity, Q", labelpad=6)
    ax.set_ylabel("Price, P", labelpad=6)
    return fig, ax


def label(ax, x, y, text, color, **kw):
    ax.text(x, y, text, color=color, fontsize=FONT, fontweight="bold", zorder=8, **kw)


def guide(ax, pts):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=INK, lw=1, ls=":", zorder=6)


def save(fig, name):
    fig.savefig(OUT / name, format="pdf")
    if SCRATCH:
        fig.savefig(SCRATCH / name.replace(".pdf", ".png"), dpi=110)
    plt.close(fig)
    print("wrote", name)


def setter():
    fig, ax = base([Q_STAR, Q_F], [r"$Q^*$", r"$Q_F$"], [MC, P_STAR, A],
                   [r"$\mathrm{MC}$", r"$P^*$", r"$P_0$"])
    qs = np.linspace(0, Q_STAR, 50)
    ax.fill_between(qs, P_STAR, A - B * qs, color=CS_AREA, zorder=1)
    ax.fill_between([0, Q_STAR], MC, P_STAR, color=PS_AREA, zorder=1)
    qd = np.linspace(Q_STAR, Q_F, 50)
    ax.fill_between(qd, MC, A - B * qd, color=DWL_AREA, zorder=1)
    ax.plot([0, A / B], [A, 0], color=DEMAND, lw=2.6, zorder=5)
    ax.plot([0, A / (2 * B)], [A, 0], color=DEMAND, lw=2, ls=(0, (6, 3)), zorder=5)
    ax.axhline(MC, color=COST, lw=2.4, zorder=4)
    guide(ax, [(Q_STAR, 0), (Q_STAR, P_STAR), (0, P_STAR)])
    guide(ax, [(Q_F, 0), (Q_F, MC)])
    label(ax, 6, 70, "CS", DEMAND, ha="center", va="center")
    label(ax, 8, 40, "PS", COST, ha="center", va="center")
    label(ax, 27, 33, "DWL", INK, ha="center", va="center")
    label(ax, 33, 38, "Demand", DEMAND, ha="left", va="bottom")
    label(ax, 23.5, 8, "MR", DEMAND, ha="left", va="center")
    label(ax, 51.5, MC + 3, "MC", COST, ha="right", va="bottom")
    save(fig, "help-setter.pdf")


def market():
    fig, ax = base([Q_EQ], [r"$Q^*$"], [MC, P_EQ, A], [r"$P_S$", r"$P^*$", r"$P_0$"])
    qs = np.linspace(0, Q_EQ, 50)
    ax.fill_between(qs, P_EQ, A - B * qs, color=CS_AREA, zorder=1)
    ax.fill_between(qs, MC + B * qs, P_EQ, color=PS_AREA, zorder=1)
    ax.plot([0, A / B], [A, 0], color=DEMAND, lw=2.6, zorder=5)
    ax.plot([0, 44], [MC, MC + B * 44], color=COST, lw=2.6, zorder=5)
    guide(ax, [(Q_EQ, 0), (Q_EQ, P_EQ), (0, P_EQ)])
    ax.plot(Q_EQ, P_EQ, "o", ms=8, color=INK, zorder=9)
    label(ax, 6, 70, "CS", DEMAND, ha="center", va="center")
    label(ax, 6, 50, "PS", COST, ha="center", va="center")
    label(ax, 36, 30, "Demand", DEMAND, ha="left", va="bottom")
    label(ax, 38, 84, "Supply", COST, ha="left", va="center")   # below the line, clear of it (Div, 12/8)
    save(fig, "help-market.pdf")


setter()
market()
