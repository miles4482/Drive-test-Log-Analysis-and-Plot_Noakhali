#!/usr/bin/env python3
"""Find idle feeder swaps and draw one map per site."""
from __future__ import annotations

import json
from pathlib import Path

from merge_and_analyze import (
    MERGED_CSV,
    best_server,
    feeder_web_payload,
    find_feeder_swaps,
    load_merged_csv,
    plot_feeder_swap_map,
    strongest_fix,
)

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output" / "feeder_swaps.json"
MAPS = ROOT / "output" / "plots" / "feeder"
WEB = ROOT / "web" / "feeder_swaps.js"


def main() -> None:
    if not MERGED_CSV.exists():
        raise SystemExit(f"Missing {MERGED_CSV}")
    idle = best_server(strongest_fix(load_merged_csv()))
    swaps = find_feeder_swaps(idle)
    payload = feeder_web_payload(swaps)
    OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    WEB.write_text("const FEEDER = " + json.dumps(payload) + ";\n", encoding="utf-8")
    MAPS.mkdir(parents=True, exist_ok=True)
    by_site = {item["site"]: item for item in swaps}
    for item in payload:
        plot_feeder_swap_map(idle, by_site[item["site"]], MAPS / f"{item['site']}.png")
        print("feeder", item["site"], item["kind"], flush=True)
    print(f"wrote {OUT} ({len(payload)} sites)", flush=True)


if __name__ == "__main__":
    main()
