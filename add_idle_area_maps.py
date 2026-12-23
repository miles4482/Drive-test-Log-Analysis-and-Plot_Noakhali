#!/usr/bin/env python3
"""Draw one idle map under each Active poor segment and write the comparison note."""
from __future__ import annotations

import json
from pathlib import Path

import generate_excel_report as ger
from merge_and_analyze import (
    LOGIC_LOCK,
    best_carrier,
    best_server,
    find_bad_spots,
    idle_vs_active_note,
    load_active_merged,
    load_merged_csv,
    plot_idle_area_maps,
    remember_seen_sectors,
    select_active_report,
    strongest_fix,
)

ROOT = Path(__file__).resolve().parent
BOOK = ROOT / "output" / "Noakhali_DriveTest_Report_v1.00.xlsx"
CLEAN = ROOT / "output" / "Noakhali_DriveTest_Report_clean.xlsx"
IDLE_DIR = ROOT / "output" / "plots" / "idle_area"
NOTES = ROOT / "output" / "idle_vs_active_notes.json"


def main() -> None:
    idle = load_merged_csv()
    active = select_active_report(load_active_merged())
    remember_seen_sectors("Idle", idle)
    remember_seen_sectors("Active", active)
    idle_track = best_server(strongest_fix(idle))
    active_track = best_carrier(active)
    spots = find_bad_spots(active_track, "RSRP")
    locked = LOGIC_LOCK["counts"].get("Bad Spot RSRP_Active", (None, None))[0]
    if locked is not None and len(spots) != locked:
        raise SystemExit(f"active poor segments {len(spots)}, locked {locked}")
    IDLE_DIR.mkdir(parents=True, exist_ok=True)
    print(f"drawing {len(spots)} idle-area maps", flush=True)
    pngs = plot_idle_area_maps(idle_track, active_track, spots, IDLE_DIR)
    notes = [idle_vs_active_note(active_track, idle_track, spots.iloc[i]) for i in range(len(spots))]
    NOTES.write_text(
        json.dumps([{"n": i, "coverage": cov, "serving": serving} for i, (cov, serving) in enumerate(notes, start=1)]),
        encoding="utf-8",
    )
    if not CLEAN.exists():
        CLEAN.write_bytes(BOOK.read_bytes())
    else:
        BOOK.write_bytes(CLEAN.read_bytes())
    ger.place_active_idle_area_maps(BOOK, BOOK, pngs, CLEAN)
    ger.refresh_idle_area_maps(BOOK, BOOK, pngs, notes)
    print("idle-area maps placed", flush=True)


if __name__ == "__main__":
    main()
