"""Build excel/excel_check.xlsx: the clean loan data plus a sheet that recomputes
the charge-off rate by industry x Appalachian status with Excel formulas and compares
it with the Python result saved by the notebook.

Run from the project folder after the notebook:  python scripts/build_excel_check.py
"""
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

PROJECT = Path(__file__).resolve().parent.parent
clean = pd.read_csv(PROJECT / "data" / "processed" / "clean_loans.csv")
python_pivot = pd.read_csv(PROJECT / "data" / "processed" / "python_pivot_industry_x_appalachian.csv", index_col=0)

FONT = "Arial"
HEADER_FILL = PatternFill("solid", start_color="1F3864")
INPUT_BLUE = Font(name=FONT, color="0000FF")
thin = Side(style="thin", color="BFBFBF")

wb = Workbook()

# --- Sheet 1: how to use -------------------------------------------------------
readme = wb.active
readme.title = "Read me"
lines = [
    ("Excel check: charge-off rate by industry x Appalachian status", True),
    ("", False),
    ("Purpose: confirm that Excel, working from the same clean data, gets the same numbers as the Python notebook.", False),
    ("", False),
    ("Sheets", True),
    ("clean_loans: one row per closed Ohio SBA 7(a) loan, FY2000-FY2015 (exported by the notebook).", False),
    ("Excel_vs_Python: Excel formulas (AVERAGEIFS / COUNTIFS) next to the Python results, with a match check.", False),
    ("", False),
    ("Build the PivotTable yourself (about 1 minute)", True),
    ("1. Click any cell in the clean_loans table, then Insert > PivotTable > New Worksheet.", False),
    ("2. Drag 'industry' to Rows and 'is_appalachian' to Columns.", False),
    ("3. Drag 'default' to Values, click it > Value Field Settings > Average.", False),
    ("4. Format the values as Percentage with 1 decimal. Compare with the Excel_vs_Python sheet.", False),
    ("", False),
    ("Key", True),
    ("default: 1 = charged off, 0 = paid in full.  is_appalachian: 1 = one of Ohio's 32 ARC counties.", False),
    ("Blue numbers in Excel_vs_Python are values pasted from the Python notebook (key source: "
     "data/processed/python_pivot_industry_x_appalachian.csv). Black numbers are live Excel formulas.", False),
]
for row, (text, bold) in enumerate(lines, start=1):
    cell = readme.cell(row=row, column=1, value=text)
    cell.font = Font(name=FONT, bold=bold, size=14 if row == 1 else 11)
readme.column_dimensions["A"].width = 120

# --- Sheet 2: the data ---------------------------------------------------------
data = wb.create_sheet("clean_loans")
columns = list(clean.columns)
data.append(columns)
for record in clean.itertuples(index=False):
    data.append([None if (isinstance(v, float) and pd.isna(v)) else v for v in record])
n_rows = len(clean) + 1
table = Table(displayName="clean_loans", ref=f"A1:{get_column_letter(len(columns))}{n_rows}")
table.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
data.add_table(table)
for i, name in enumerate(columns, start=1):
    data.column_dimensions[get_column_letter(i)].width = max(12, len(name) + 2)
    for cell in data.iter_rows(min_row=1, max_row=1, min_col=i, max_col=i):
        cell[0].font = Font(name=FONT, bold=True, color="FFFFFF")
data.freeze_panes = "A2"

col = {name: get_column_letter(i) for i, name in enumerate(columns, start=1)}
rng = lambda name: f"clean_loans!${col[name]}$2:${col[name]}${n_rows}"
IND, APP, DEF = rng("industry"), rng("is_appalachian"), rng("default")

# --- Sheet 3: Excel vs Python --------------------------------------------------
check = wb.create_sheet("Excel_vs_Python")
headers = ["Industry",
           "Excel: rate Appalachian", "Excel: rate non-Appalachian", "Excel: rate all",
           "Excel: loans Appalachian", "Excel: loans non-Appalachian",
           "Python: rate Appalachian", "Python: rate non-Appalachian", "Python: rate all",
           "Max difference", "Match?"]
check.append(headers)
for c in range(1, len(headers) + 1):
    cell = check.cell(row=1, column=c)
    cell.font = Font(name=FONT, bold=True, color="FFFFFF")
    cell.fill = HEADER_FILL
    cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
check.row_dimensions[1].height = 45

industries = [i for i in python_pivot.index if i != "Grand Total"]
for r, industry in enumerate(industries + ["Grand Total"], start=2):
    is_total = industry == "Grand Total"
    check.cell(row=r, column=1, value=industry)
    ind_crit = "" if is_total else f",{IND},$A{r}"
    rate = lambda app: (f'=IF(COUNTIFS({APP},{app}{ind_crit})=0,"",AVERAGEIFS({DEF},{APP},{app}{ind_crit}))')
    count = lambda app: f"=COUNTIFS({APP},{app}{ind_crit})"
    check.cell(row=r, column=2, value=rate(1))
    check.cell(row=r, column=3, value=rate(0))
    check.cell(row=r, column=4, value=f"=AVERAGE({DEF})" if is_total else f"=AVERAGEIFS({DEF},{IND},$A{r})")
    check.cell(row=r, column=5, value=count(1))
    check.cell(row=r, column=6, value=count(0))
    for c, key in [(7, "default_rate_appalachian"), (8, "default_rate_non_appalachian"), (9, "default_rate_all")]:
        value = python_pivot.loc[industry, key]
        cell = check.cell(row=r, column=c, value=None if pd.isna(value) else float(value))
        cell.font = INPUT_BLUE
    check.cell(row=r, column=10, value=(f'=MAX(IF(B{r}="",0,ABS(B{r}-G{r})),IF(C{r}="",0,ABS(C{r}-H{r})),ABS(D{r}-I{r}))'))
    # Python values are rounded to 4 decimals, so allow half a unit in the 4th decimal
    check.cell(row=r, column=11, value=f'=IF(J{r}<=0.00005,"Match","CHECK")')
    for c in range(1, 12):
        cell = check.cell(row=r, column=c)
        if c != 7 and c != 8 and c != 9:
            cell.font = Font(name=FONT, bold=is_total)
        else:
            cell.font = Font(name=FONT, color="0000FF", bold=is_total)
        cell.border = Border(top=thin, bottom=thin)
        if c in (2, 3, 4, 7, 8, 9):
            cell.number_format = "0.0%"
        elif c in (5, 6):
            cell.number_format = "#,##0"
        elif c == 10:
            cell.number_format = "0.000000"

last = len(industries) + 2
note_row = last + 2
check.cell(row=note_row, column=1, value=(
    f'=IF(COUNTIF(K2:K{last},"Match")={len(industries) + 1},"All {len(industries) + 1} rows match the Python notebook.",'
    f'"Some rows differ - see the Match? column.")')).font = Font(name=FONT, bold=True)
check.cell(row=note_row + 1, column=1, value=(
    "Python values (blue) come from the notebook, section 6, rounded to 4 decimals "
    "(data/processed/python_pivot_industry_x_appalachian.csv).")).font = Font(name=FONT, italic=True, color="666666")
check.column_dimensions["A"].width = 32
for c in range(2, 12):
    check.column_dimensions[get_column_letter(c)].width = 15
check.freeze_panes = "B2"

wb.move_sheet("Excel_vs_Python", offset=-1)
out = PROJECT / "excel" / "excel_check.xlsx"
wb.save(out)
print(f"Saved {out} ({len(clean):,} loan rows, {len(industries)} industries)")
