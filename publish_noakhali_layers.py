#!/usr/bin/env python3
"""Add Noakhali Layer 3 sheets that state what the uploaded files contain."""
from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from workbook_slots import next_ids

ROOT = Path(__file__).resolve().parent
BOOK = ROOT / "output" / "Noakhali_DriveTest_Report_v1.01.xlsx"
LATEST = ROOT / "output" / "Noakhali_DriveTest_Report.xlsx"
TMP = ROOT / "output" / "_noakhali_layer_sheets.xlsx"

NAVY = "1B4F72"
WHITE = "FFFFFF"
INK = "1A1A1A"


def _sheet(ws, title: str, lines: list[str]) -> None:
    ws.sheet_view.showGridLines = False
    ws.freeze_panes = None
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.column_dimensions["A"].width = 140
    ws.merge_cells("A1:F1")
    cell = ws["A1"]
    cell.value = title
    cell.font = Font(name="Calibri", size=16, bold=True, color=WHITE)
    cell.fill = PatternFill("solid", fgColor=NAVY)
    cell.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[1].height = 28
    for index, line in enumerate(lines, start=3):
        ws.merge_cells(start_row=index, start_column=1, end_row=index, end_column=6)
        item = ws.cell(index, 1, line)
        item.font = Font(name="Calibri", size=12, color=INK)
        item.alignment = Alignment(wrap_text=True, vertical="center")
        ws.row_dimensions[index].height = 36


def build_temp() -> None:
    wb = Workbook()
    l3 = wb.active
    l3.title = "L3 parameter report"
    _sheet(
        l3,
        "L3 parameter report",
        [
            "The Noakhali repository has no data Layer 3 archive.",
            "A Robi versus Grameenphone parameter comparison cannot be computed from the uploaded files.",
            "No parameter rows are invented for this sheet.",
            "Voice Layer 3 for the drop and fail calls is on sheet Call Drop_Fail RCA.",
        ],
    )
    volte = wb.create_sheet("Volte Call Analysis")
    _sheet(
        volte,
        "Volte Call Analysis",
        [
            "The uploaded voice Layer 3 covers 6 dropped-call sessions and 7 failed-call sessions.",
            "On 4 of the dropped-call sessions, the A and B files are the same dump.",
            "The other dropped-call sessions, and every failed-call session, have separate A and B files.",
            "A Robi versus Grameenphone call-flow ladder is not drawn from the completed-call setup file.",
            "Banglalink is not in this Noakhali campaign.",
            "Call setup times are on sheet VoLTE CST ANALYSIS.",
            "Dropped and failed calls are on sheet Call Drop_Fail RCA.",
        ],
    )
    wb.save(TMP)


def _graft_one(parts: dict[str, bytes], sheet_name: str, sheet_xml: bytes) -> None:
    slot = next_ids(parts)
    sheet_part = f"xl/worksheets/sheet{slot['sheet']}.xml"
    rid = f"rId{slot['rid']}"
    parts[sheet_part] = sheet_xml
    workbook = parts["xl/workbook.xml"].decode("utf-8")
    from workbook_slots import insert_before_chart_data

    workbook = insert_before_chart_data(
        workbook,
        f'<sheet name="{sheet_name}" sheetId="{slot["sheet_id"]}" state="visible" r:id="{rid}"/>',
    )
    parts["xl/workbook.xml"] = workbook.encode("utf-8")
    rels = parts["xl/_rels/workbook.xml.rels"].decode("utf-8")
    rels = rels.replace(
        "</Relationships>",
        '<Relationship Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
        f'Target="/{sheet_part}" Id="{rid}"/></Relationships>',
        1,
    )
    parts["xl/_rels/workbook.xml.rels"] = rels.encode("utf-8")
    content = parts["[Content_Types].xml"].decode("utf-8")
    content = content.replace(
        "</Types>",
        f'<Override PartName="/{sheet_part}" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>',
        1,
    )
    parts["[Content_Types].xml"] = content.encode("utf-8")


def graft() -> None:
    with zipfile.ZipFile(TMP) as zf:
        temp = {name: zf.read(name) for name in zf.namelist()}
    # openpyxl writes the first sheet as sheet1 and the second as sheet2.
    with zipfile.ZipFile(BOOK) as zf:
        parts = {name: zf.read(name) for name in zf.namelist()}
    _graft_one(parts, "L3 parameter report", temp["xl/worksheets/sheet1.xml"])
    _graft_one(parts, "Volte Call Analysis", temp["xl/worksheets/sheet2.xml"])
    tmp = BOOK.with_suffix(".xlsx.tmp")
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, data in parts.items():
            zf.writestr(name, data)
    tmp.replace(BOOK)
    shutil.copyfile(BOOK, LATEST)


def main() -> None:
    if not BOOK.exists():
        raise SystemExit(f"Missing {BOOK}")
    build_temp()
    graft()
    print("wrote", BOOK)


if __name__ == "__main__":
    main()
