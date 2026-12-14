# Building the Tableau Public dashboard

About 30–45 minutes in Tableau Desktop or the free Tableau Public app. Both CSVs in this folder come from the notebook, section 5.

| File | Rows | Use |
|---|---|---|
| `tableau_loans.csv` | 36,938 (one per loan) | **Main source.** Every sheet uses it, so the filters apply everywhere. |
| `tableau_county_summary.csv` | 88 (one per county) | Optional. Pre-aggregated county numbers, useful for checking the map. |

## 1. Connect and set up fields

1. **Connect → Text file →** `tableau_loans.csv`.
2. On the data source page, check these field types:
   - `county`: click the type icon, then **Geographic Role → County**.
   - `state`: **Geographic Role → State/Province**.
   - `county_fips`: change it to **String**. It's a backup key if any county doesn't map.
   - `approval_year`: change it to **String**, or keep it as a number but treat it as a discrete dimension.
   - `default` and `is_appalachian`: keep as **Number (whole)**.
3. Create the calculated fields (**Analysis → Create Calculated Field**):

| Name | Formula | Notes |
|---|---|---|
| `Charge-off Rate` | `AVG([default])` | Format as Percentage, 1 decimal |
| `Loans` | `COUNT([default])` | Number of loans |
| `Region` | `IF [is_appalachian] = 1 THEN "Appalachian Ohio" ELSE "Non-Appalachian Ohio" END` | For filters and tooltips |
| `Loans (millions $)` | `SUM([loan_amount]) / 1000000` | Optional, for tooltips |

## 2. Sheet 1: county map

1. Double-click `county`. Tableau draws an Ohio county map; if it asks, set the state to Ohio, or drag `state` to Detail.
2. Change the mark type to **Map** (filled). Drag `Charge-off Rate` to **Color**.
3. Color: **Edit Colors → Sequential, single hue** (blue or orange). Avoid red-green.
4. Drag `Loans`, `arc_status` and `Region` to **Tooltip**. Edit the tooltip to read something like:
   `<county> County (<arc_status>) — <Charge-off Rate> of <Loans> loans charged off`.
5. **Small counties:** 17 counties have fewer than 50 loans, so their rates are noisy. Create a parameter `Min loans` (integer, default 50) and a calculated field `Enough loans` = `[Loans] >= [Min loans]`. Drag it to Filters and keep `True`. Show the parameter control so viewers can change it.
6. Optional: outline the Appalachian counties by dragging `Region` to **Detail**, or use a dual-layer map with `Region` as the border.
7. Title: **"Charge-off rate by Ohio county, FY2000–2015"**.

## 3. Sheet 2: charge-off rate by industry

1. `industry` → Rows, `Charge-off Rate` → Columns. Sort descending.
2. Drag `Loans` to Label or Tooltip so viewers see the sample size.
3. Optional: filter to the 10 largest sectors (Filter on `industry` → **Top** → By field: Top 10 by `Loans`).
4. Add a reference line: **Analytics → Average Line**, or use a constant 15.7%, the Ohio overall rate.

## 4. Sheet 3: trend by approval year

1. `approval_year` (discrete) → Columns, `Charge-off Rate` → Rows, mark type **Line**.
2. Shade the recession: **Analytics → Reference Band** across FY2008–FY2009, labeled "Great Recession".
3. Optional: drag `Region` to Color to compare Appalachian and non-Appalachian lines. They track each other closely, which matches the notebook's finding.

## 5. Dashboard

1. **New Dashboard**, size **Automatic** or 1200 × 800.
2. Layout: map on the left (about 55% of the width), industry bars on the top right, year trend on the bottom right.
3. Filters: show **industry** (multi-select dropdown), **approval_year** (range slider, or multi-select if the field is a string), **Region**, and **loan_program**. On each filter, click the dropdown → **Apply to Worksheets → All Using This Data Source**.
4. Use the map as a filter: select the map sheet → **Use as Filter** (funnel icon). Clicking a county then filters the other two charts.
5. Add a text box at the top with a one-line takeaway, plus a source line: *Data: SBA 7(a) FOIA (as of Sept 30, 2026), ARC County Economic Status FY2027. Closed loans only (paid in full or charged off).*

## 6. Publish

- **Tableau Public app:** File → **Save to Tableau Public As…**, then sign in.
- **Tableau Desktop:** Server → **Tableau Public → Save to Tableau Public As…**.
- On your Tableau Public profile, open the viz, copy its link, and paste it into the README (the `Dashboard` link near the top).

## Check your numbers against the notebook

With no filters applied, the dashboard should show:
- Ohio overall: **15.7%** of 36,938 loans
- Appalachian Ohio: **15.6%** (4,495 loans); non-Appalachian: **15.7%** (32,443 loans)
- Highest year: **FY2006, 27.8%**
- Highest of the 10 largest industries: **Accommodation & Food Services, 19.2%**; lowest: **Health Care, 9.1%**
