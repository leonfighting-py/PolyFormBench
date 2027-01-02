#!/usr/bin/env python3
"""Replay archived M4 prompt outputs, with no inference, credentials or network."""
from pathlib import Path
import argparse

from run_eval import ARCHIVE, ROOT, run_evaluation
from build_leaderboard import build_leaderboard


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=ROOT / "outputs/v0.4")
    dest = parser.parse_args().out_dir
    dirs = []
    for path in sorted((ROOT / "results/m4_v0.3/preds").iterdir()):
        if not path.is_dir():
            continue
        out = dest / path.name
        adapter = "native" if path.name.startswith("native_") else path.name
        result = run_evaluation(adapter, path, out, "M4 simulation / " + path.name, bundle=ARCHIVE)
        if not result["complete"]:
            raise SystemExit(f"Incomplete run. Inspect {out / 'eval_summary.json'}")
        print(path.name, result["n_scored"], "papers", result["conversion"])
        dirs.append(out)
    if len(dirs) != 5:
        raise SystemExit("Expected all five archived arms")
    build_leaderboard(dirs, dest / "comparison.md", dest / "comparison.csv")


if __name__ == "__main__":
    main()
