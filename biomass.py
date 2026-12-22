"""Estimating forest biomass with LiDAR plots."""

import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import LeaveOneGroupOut, cross_val_predict


def features(rows):
    x = np.array([[r["p95_m"], r["cover"]] for r in rows], dtype=float)
    if not len(rows) or not np.isfinite(x).all() or (x<=0).any() or (x[:,1]>1).any():
        raise ValueError("Use positive heights and cover fractions up to 1")
    return np.log(x)


def analyze(data):
    rows = data["plots"]
    x = features(rows)
    y = np.array([p["biomass_mg_ha"] for p in rows])
    block = [p["block"] for p in rows]
    if len(set(block)) < 3 or min(y) <= 0 or not np.isfinite(y).all():
        raise ValueError("Need positive biomass and at least three blocks")
    fraction = data["carbon_fraction"]
    if not 0 < fraction <= 1:
        raise ValueError("Invalid carbon fraction")
    reg = LinearRegression()
    fitted = cross_val_predict(reg, x, np.log(y), groups=block, cv=LeaveOneGroupOut())
    error = np.exp(fitted)-y
    reg.fit(x, np.log(y))
    estimates = np.exp(reg.predict(features(data["stands"])))
    stands = []
    for item,pred in zip(data["stands"],estimates):
        if not 0 < item["ha"] < float("inf"):
            raise ValueError("Area must be positive")
        stands.append(dict(id=item["id"], biomass_mg_ha=round(float(pred),2),
                           carbon_mg=round(float(pred)*item["ha"]*fraction,2)))
    return dict(plots=len(rows),blocks=len(set(block)),mae_mg_ha=round(float(np.mean(abs(error))),2),
                bias_mg_ha=round(float(error.mean()),2),stands=stands)

def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", default=Path(__file__).with_name("example.json"))
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        report = analyze(payload)
        output = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
        if args.output:
            args.output.write_text(output + "\n", encoding="utf-8")
        else:
            print(output)
    except (ValueError, KeyError, TypeError, OSError, IndexError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
