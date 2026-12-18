"""Does the code still reproduce the committed metrics?

    python scripts/check_metrics.py [--ref HEAD]

Rebuilds every metrics file in a temporary folder, under the definition the
committed manifest records (weights, goods, denominator), and compares each
one with the committed copy by value. data/metrics/ itself is not touched.

A row is identified by the columns ahead of the first float column (date and
country, date and HS2, ...); every other column is compared. "identical"
means every value is equal; "within 1e-12" is the relative tolerance of the
refactor gate (tests/test_reproduce.py). The exit code is the verdict: 0 only
if every committed file is reproduced.

A difference is the code's doing only when the panel is the one the committed
metrics were built from; the "inputs" line says whether it is.
"""
from __future__ import annotations

import argparse
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from tri import config  # noqa: E402

RTOL = 1e-12
METRICS = "data/metrics"   # the folder as git names it


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=REPO, check=True, capture_output=True).stdout


def committed(ref: str, name: str) -> bytes:
    return git("show", f"{ref}:{METRICS}/{name}")


def compare(old: pd.DataFrame, new: pd.DataFrame) -> dict:
    """One metrics file by value: `old` is the committed copy, `new` the rebuild."""
    first_float = next((i for i, t in enumerate(old.dtypes) if pd.api.types.is_float_dtype(t)), len(old.columns))
    keys = list(old.columns[:first_float])
    out = {"rows": len(old), "only_ref": 0, "only_new": 0, "columns": sorted(set(old.columns) ^ set(new.columns)),
           "max_abs": 0.0, "max_rel": 0.0, "worst": "", "equal": True, "close": True}
    if not set(keys) <= set(new.columns):
        out.update(equal=False, close=False, worst=f"key columns {keys} are not in the rebuild")
        return out
    assert not old.duplicated(keys).any() and not new.duplicated(keys).any(), f"{keys} do not identify a row"

    m = old.merge(new, on=keys, how="outer", suffixes=("_ref", "_new"), indicator=True)
    out["only_ref"] = int((m["_merge"] == "left_only").sum())
    out["only_new"] = int((m["_merge"] == "right_only").sum())
    both = m[m["_merge"] == "both"]
    for c in old.columns[first_float:]:
        if c not in new.columns:
            continue
        a, b = both[c + "_ref"].to_numpy(), both[c + "_new"].to_numpy()
        if not pd.api.types.is_float_dtype(old[c]):          # a count or a label: equal or not
            if not (a == b).all():
                out.update(equal=False, close=False, max_abs=np.inf, max_rel=np.inf, worst=c)
            continue
        a, b = a.astype(float), b.astype(float)
        same = (a == b) | (np.isnan(a) & np.isnan(b))
        if same.all():
            continue
        out["equal"] = False
        out["close"] &= bool(np.isclose(b, a, rtol=RTOL, atol=0.0, equal_nan=True).all())
        gap = np.where(same, 0.0, np.abs(b - a))
        gap = np.where(np.isnan(gap), np.inf, gap)           # a number against a missing value
        rel = np.divide(gap, np.abs(a), out=np.full_like(gap, np.inf), where=np.abs(a) > 0)
        rel = np.where(gap == 0, 0.0, rel)
        if gap.max() > out["max_abs"]:
            row = both.iloc[int(gap.argmax())]
            where = ", ".join(f"{row[k]:%Y-%m}" if isinstance(row[k], pd.Timestamp) else str(row[k]) for k in keys)
            out.update(max_abs=float(gap.max()), worst=f"{c} at {where}")
        out["max_rel"] = max(out["max_rel"], float(rel.max()))
    return out


def verdict(r: dict | None) -> str:
    if r is None:
        return "NOT REBUILT"
    if r["only_ref"] or r["only_new"] or r["columns"] or not r["close"]:
        return "DIFFERENT"
    return "identical" if r["equal"] else f"within {RTOL:g}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ref", default="HEAD", help="commit, branch or tag whose data/metrics is the reference (default HEAD)")
    args = ap.parse_args()

    ref_manifest = json.loads(committed(args.ref, "metrics-manifest.json"))
    # Manifests written before the goods level became a choice (2026-12) have no "goods": those metrics are HS10.
    definition = {"weights": ref_manifest["weights"], "goods": ref_manifest.get("goods", "HS10"),
                  "renormalize": ref_manifest["renormalize"]}
    defaults = {"weights": config.WEIGHT_MODE_DEFAULT, "goods": config.GOODS_LEVEL_DEFAULT,
                "renormalize": config.RENORMALIZE_DEFAULT}
    listing = git("ls-tree", "-r", "--name-only", args.ref, METRICS + "/").decode().splitlines()
    names = sorted(Path(p).name for p in listing if p.endswith(".parquet"))

    with tempfile.TemporaryDirectory() as tmp:
        build = subprocess.run(
            [sys.executable, str(REPO / "scripts" / "build_metrics.py"), "--out", tmp,
             "--weights", definition["weights"], "--goods", definition["goods"], "--renormalize", definition["renormalize"]],
            cwd=REPO, capture_output=True, text=True)
        if build.returncode:
            print(build.stdout, build.stderr, sep="\n")
            return 2
        new_manifest = json.loads((Path(tmp) / "metrics-manifest.json").read_text())
        rebuilt = {p.name for p in Path(tmp).glob("*.parquet")}
        results = {name: compare(pd.read_parquet(io.BytesIO(committed(args.ref, name))), pd.read_parquet(Path(tmp) / name))
                   if name in rebuilt else None for name in names}
    extra = sorted(rebuilt - set(names))

    say = lambda d: " ".join(f"{k}={v}" for k, v in d.items())  # noqa: E731
    same_panel = ref_manifest.get("panel") == new_manifest.get("panel")
    print(f"reference  {args.ref} ({git('rev-parse', '--short', args.ref).decode().strip()}): {say(definition)}, "
          f"through {ref_manifest['last_month']}")
    print("defaults   " + ("the same definition" if defaults == definition
                           else f"DIFFERENT ({say(defaults)}); the rebuild uses the reference's definition"))
    print("inputs     " + ("the panel the reference was built from" if same_panel
                           else "NOT the panel the reference was built from: a difference below may be data, not code"))
    print(f"rebuild    through {new_manifest['last_month']}\n")

    print(f"{'file':<24}{'rows':>6}{'only ref':>10}{'only new':>10}{'max |diff|':>12}{'max rel':>10}  verdict")
    for name, r in results.items():
        if r is None:
            print(f"{name:<24}{'':>48}  {verdict(r)}")
            continue
        print(f"{name:<24}{r['rows']:>6}{r['only_ref']:>10}{r['only_new']:>10}{r['max_abs']:>12.3g}{r['max_rel']:>10.3g}  {verdict(r)}"
              + (f"   worst: {r['worst']}" if r["worst"] else "")
              + (f"   columns in one only: {r['columns']}" if r["columns"] else ""))
    for name in extra:
        print(f"{name:<24}{'':>48}  NOT IN THE REFERENCE")

    reproduced = [r is not None and verdict(r) != "DIFFERENT" for r in results.values()]
    ok = all(reproduced)
    print(f"\nRESULT: {sum(reproduced)} of {len(names)} committed files reproduced. "
          + ("The code reproduces the reference." if ok else "NOT reproduced.")
          + (f" {len(extra)} file(s) the reference does not have were not compared." if extra else ""))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
