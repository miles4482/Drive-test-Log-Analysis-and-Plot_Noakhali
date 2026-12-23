"""Pick unused worksheet, drawing, sheet, and relationship ids in an xlsx package."""
from __future__ import annotations

import re


def next_ids(parts: dict[str, bytes]) -> dict[str, int]:
    sheets = [
        int(match.group(1))
        for name in parts
        if (match := re.fullmatch(r"xl/worksheets/sheet(\d+)\.xml", name))
    ]
    drawings = [
        int(match.group(1))
        for name in parts
        if (match := re.fullmatch(r"xl/drawings/drawing(\d+)\.xml", name))
    ]
    workbook = parts["xl/workbook.xml"].decode("utf-8")
    rels = parts["xl/_rels/workbook.xml.rels"].decode("utf-8")
    sheet_ids = [int(value) for value in re.findall(r'sheetId="(\d+)"', workbook)]
    rids = [int(value) for value in re.findall(r'Id="rId(\d+)"', rels)]
    return {
        "sheet": max(sheets + [0]) + 1,
        "drawing": max(drawings + [0]) + 1,
        "sheet_id": max(sheet_ids + [0]) + 1,
        "rid": max(rids + [0]) + 1,
    }


def insert_before_chart_data(workbook: str, sheet_tag: str) -> str:
    """Insert a sheet tag immediately before the hidden _ChartData sheet."""
    match = re.search(r'<sheet\b[^>]*\bname="_ChartData"', workbook)
    if match is None:
        raise SystemExit('workbook has no _ChartData sheet')
    return workbook[: match.start()] + sheet_tag + workbook[match.start() :]
