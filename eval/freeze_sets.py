"""Masader, Week 8: draw and freeze the evaluation sets before any tuning.

    python3 freeze_sets.py candidates.csv --seed 20261019 --test 15 --out sets/
    python3 freeze_sets.py --verify sets/manifest.json

candidates.csv has one row per candidate request, written from the fixed
recipe in Section 9 of the proposal, with at least these columns:

    candidate_id, stratum, week, topic, questions, eligible, eligibility_reason

and optionally snapshot_path (a file or folder holding the raw items saved for
that request). Ineligible candidates stay in the file with their reason; they
are logged, never silently dropped.

For each stratum the eligible candidates are sorted by candidate_id, shuffled
with a random generator seeded from --seed and the stratum name, and assigned
in order to the development set, the validation set, the final test set and
the reserve list. Nobody picks individual requests. The script writes one CSV
per set, ineligible.csv, and manifest.json with the seed, the counts and a
SHA-256 hash of every set file, every request row and every snapshot. Commit
and tag the output before prompt work starts.

--verify recomputes every hash in a manifest and exits with an error if any
file or snapshot has changed (test A16). Only the Python standard library is
used.
"""

import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import random
import sys

SETS = ("development", "validation", "final_test", "reserve")


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_path(path):
    """Hash a file, or a folder as the sorted list of its files' paths and hashes."""
    if os.path.isdir(path):
        parts = []
        for root, _, files in sorted(os.walk(path)):
            for name in sorted(files):
                p = os.path.join(root, name)
                parts.append(f"{os.path.relpath(p, path)}:{sha256_path(p)}")
        return sha256_bytes("\n".join(parts).encode())
    with open(path, "rb") as f:
        return sha256_bytes(f.read())


def row_hash(row, fields):
    return sha256_bytes(json.dumps([row.get(k, "") for k in fields], ensure_ascii=False).encode())


def draw(args):
    with open(args.candidates, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        rows = list(reader)
    need = {"candidate_id", "stratum", "eligible"}
    if not need <= set(fields):
        sys.exit(f"candidates file needs the columns {sorted(need)}")
    ids = [r["candidate_id"] for r in rows]
    if len(ids) != len(set(ids)):
        sys.exit("candidate_id values must be unique")

    sizes = {"development": args.dev, "validation": args.val, "final_test": args.test, "reserve": args.reserve}
    eligible = [r for r in rows if r["eligible"].strip().lower() in ("yes", "y", "true", "1")]
    ineligible = [r for r in rows if r not in eligible]
    strata = sorted({r["stratum"] for r in eligible})
    assigned = {s: [] for s in SETS}
    for stratum in strata:
        pool = sorted((r for r in eligible if r["stratum"] == stratum), key=lambda r: r["candidate_id"])
        wanted = sum(sizes.values())
        if len(pool) < wanted:
            sys.exit(f"stratum {stratum!r}: {len(pool)} eligible candidates, {wanted} needed")
        random.Random(f"{args.seed}:{stratum}").shuffle(pool)
        start = 0
        for s in SETS:
            for order, r in enumerate(pool[start:start + sizes[s]], 1):
                assigned[s].append(dict(r, set=s, draw_order=order))
            start += sizes[s]

    os.makedirs(args.out, exist_ok=True)
    out_fields = fields + ["set", "draw_order"]
    manifest = {
        "created": dt.datetime.now().isoformat(timespec="seconds"),
        "seed": args.seed,
        "candidates_file": os.path.basename(args.candidates),
        "candidates_sha256": sha256_path(args.candidates),
        "sizes_per_stratum": sizes,
        "strata": strata,
        "ineligible": len(ineligible),
        "files": {},
        "requests": {},
        "snapshots": {},
    }
    for s in SETS + ("ineligible",):
        items = assigned[s] if s != "ineligible" else [dict(r, set="ineligible", draw_order="") for r in ineligible]
        path = os.path.join(args.out, f"{s}.csv")
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=out_fields)
            w.writeheader()
            w.writerows(items)
        manifest["files"][f"{s}.csv"] = sha256_path(path)
        for r in items:
            if s == "ineligible":
                continue
            manifest["requests"][r["candidate_id"]] = {"set": s, "sha256": row_hash(r, fields)}
            snap = (r.get("snapshot_path") or "").strip()
            if snap:
                full = snap if os.path.isabs(snap) else os.path.join(os.path.dirname(os.path.abspath(args.candidates)), snap)
                if not os.path.exists(full):
                    sys.exit(f"snapshot missing for {r['candidate_id']}: {snap}")
                manifest["snapshots"][r["candidate_id"]] = {"path": full, "sha256": sha256_path(full)}
    with open(os.path.join(args.out, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    print("| Set | " + " | ".join(strata) + " | Total |")
    print("| --- | " + " | ".join("---" for _ in strata) + " | --- |")
    for s in SETS:
        counts = [sum(1 for r in assigned[s] if r["stratum"] == st) for st in strata]
        print(f"| {s} | " + " | ".join(map(str, counts)) + f" | {sum(counts)} |")
    print(f"\n{len(ineligible)} ineligible candidates logged in ineligible.csv.")
    print(f"Manifest written to {os.path.join(args.out, 'manifest.json')}; commit and tag it now.")


def verify(path):
    with open(path, encoding="utf-8") as f:
        m = json.load(f)
    base = os.path.dirname(os.path.abspath(path))
    problems = []
    for name, h in m["files"].items():
        p = os.path.join(base, name)
        if not os.path.exists(p) or sha256_path(p) != h:
            problems.append(f"set file changed or missing: {name}")
    for cid, s in m.get("snapshots", {}).items():
        if not os.path.exists(s["path"]) or sha256_path(s["path"]) != s["sha256"]:
            problems.append(f"snapshot changed or missing: {cid}")
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    print(f"All {len(m['files'])} set files and {len(m.get('snapshots', {}))} snapshots match the manifest.")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("candidates", nargs="?")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--dev", type=int, default=5, help="development requests per stratum")
    ap.add_argument("--val", type=int, default=8, help="validation requests per stratum")
    ap.add_argument("--test", type=int, default=15, help="final test requests per stratum (from pilot_analysis.py)")
    ap.add_argument("--reserve", type=int, default=8, help="reserve requests per stratum")
    ap.add_argument("--out", default="sets")
    ap.add_argument("--verify", metavar="MANIFEST")
    args = ap.parse_args()
    if args.verify:
        verify(args.verify)
    elif args.candidates and args.seed is not None:
        draw(args)
    else:
        ap.error("give a candidates file and --seed, or --verify MANIFEST")


if __name__ == "__main__":
    main()
