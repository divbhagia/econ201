"""
Numbers for Lecture 24 and its practice page: asymmetric information and the
limits of markets (CORE 10.8 to 10.11).

Run from the course root:

    python3 slides/figures/make_lecture24.py

The deck and the practice page have no figures. This script computes and
prints every number they quote, so nothing is typed twice.

The market for lemons (CORE 10.10) with two types of cars on the slides and
two types of laptops on the practice page, in place of CORE's ten cars. The
numbers are ours. Buyers cannot see quality, so they pay at most the average
value of what is in the market. Sellers who need more than that drop out,
buyers realize it, and the average is taken again over what is left.
"""

from fractions import Fraction as F

# kind: (the least the seller accepts, the most a buyer pays)
CARS = {"good": (8000, 10000), "lemon": (2000, 4000)}
LAPTOPS = {"good": (500, 650), "faulty": (100, 200)}


def gain(kinds, counts):
    return sum(n * (kinds[k][1] - kinds[k][0]) for k, n in counts.items())


def unravel(kinds, counts):
    """Rounds of (kinds in the market, the most a buyer pays, kinds that sell at it)."""
    rounds, inside = [], list(kinds)
    while True:
        avg = F(sum(counts[k] * kinds[k][1] for k in inside), sum(counts[k] for k in inside))
        stay = [k for k in inside if kinds[k][0] <= avg]
        rounds.append((inside, avg, stay))
        if stay == inside:
            return rounds
        inside = stay


def show(title, kinds, counts):
    rounds = unravel(kinds, counts)
    print(f"{title}: {counts}")
    for inside, avg, stay in rounds:
        print(f"  in the market {', '.join(inside)}: buyers pay at most ${float(avg):,.0f}; "
              f"sellers who accept it: {', '.join(stay)}")
    return rounds


if __name__ == "__main__":
    r = show("Lecture 24, cars", CARS, {"good": 1, "lemon": 1})
    assert [x[1] for x in r] == [7000, 4000] and r[-1][2] == ["lemon"]
    assert all(b - s == 2000 for s, b in CARS.values())

    base = {"good": 5, "faulty": 5}
    r = show("Practice 24, laptops", LAPTOPS, base)
    assert [x[1] for x in r] == [425, 200] and r[-1][2] == ["faulty"]
    total, kept = gain(LAPTOPS, base), gain(LAPTOPS, {"faulty": 5})
    print(f"  gain if quality is visible ${total:,}, lost ${total - kept}")
    assert (total, total - kept) == (1250, 750)

    r = show("Practice 24, part (e)", LAPTOPS, {"good": 8, "faulty": 2})
    assert len(r) == 1 and r[0][1] == 560 and r[0][2] == ["good", "faulty"]
