"""Reproduce the shipping-rule boundary experiment with Python 3."""
import csv
import itertools
import sys
from pathlib import Path

# Each row applies from its lower bound. Amounts are whole yuan and weights grams.
RULES = (
    (0, 0, (8, 14)),
    (0, 100, (0, 6)),
    (1, 0, (12, 20)),
    (1, 200, (0, 8)),
)


def expected(region, amount, weight):
    applicable = [fees for zone, lower, fees in RULES
                  if zone == region and amount >= lower]
    return applicable[-1][int(weight >= 1001)]


def shipping(region, amount, weight, mutation=""):
    threshold = (100, 200)[region]
    if mutation == "M01" and region == 0:
        threshold += 1
    if mutation == "M02" and region == 1:
        threshold += 1
    free = amount >= threshold
    heavy = weight > (1001 if mutation == "M03" else 1000)
    if mutation == "M04" and region == 1:
        heavy = weight > 1001
    if mutation == "M05" and region == 0 and free:
        heavy = weight > 1001
    if mutation == "M06" and region == 1 and free:
        heavy = weight > 1001
    base = 0 if free else (8, 12)[region]
    surcharge = (6, 8)[region] if heavy else 0
    if mutation == "M07" and free:
        surcharge = 0
    if mutation == "M08" and region == 1 and heavy:
        surcharge = 6
    if mutation == "M09" and region == 1 and heavy:
        base = 12
    if mutation == "M10" and amount == 0:
        base += 1
    return base + surcharge


def neighbors(edges, minimum):
    return sorted({edge + offset for edge in edges for offset in (-1, 0, 1)
                   if edge + offset >= minimum})


def main():
    amounts = neighbors((0, 99, 100, 199, 200), 0)
    weights = neighbors((1, 1000, 1001), 1)
    baseline = ({(0, a, 500) for a in amounts}
                | {(0, 50, w) for w in weights} | {(1, 50, 500)})
    targeted = set()
    for region, edge in enumerate((100, 200)):
        targeted.update(itertools.product(
            [region], neighbors((edge - 1, edge), 0), neighbors((1000, 1001), 1)))
    control_pool = sorted(set(itertools.product(range(2), range(40, 80), [500]))
                          - baseline)
    added = targeted - baseline
    suites = {"baseline": baseline, "control": baseline | set(control_pool[:len(added)]),
              "interaction": baseline | targeted}
    domain = list(itertools.product(range(2), range(250), range(1, 1101)))
    assert all(shipping(*case) == expected(*case) for case in domain)
    rows = []
    for name, cases in suites.items():
        killed = 0
        for i in range(1, 11):
            mutation = f"M{i:02}"
            witness = next((case for case in sorted(cases)
                            if shipping(*case, mutation) != expected(*case)), None)
            assert witness or any(shipping(*case, mutation) != expected(*case)
                                  for case in domain), mutation
            killed += witness is not None
            rows.append((name, mutation, bool(witness), *(witness or ("", "", "")),
                         expected(*witness) if witness else "",
                         shipping(*witness, mutation) if witness else ""))
        print(f"{name}: {len(cases)} cases, {killed}/10 mutants killed")
    output = Path(__file__).resolve().parent
    for filename, columns, data in (
        ("results.csv", ("suite", "mutant", "killed", "region", "amount", "weight",
                         "expected", "actual"), rows),
        ("cases.csv", ("suite", "region", "amount", "weight", "expected"),
         ((name, *case, expected(*case)) for name, cases in suites.items()
          for case in sorted(cases))),
    ):
        with (output / filename).open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(columns)
            writer.writerows(data)
    print(sys.version.split()[0], len(domain), "oracle checks")


if __name__ == "__main__":
    main()
