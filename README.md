# What Predicts Small-Business Loan Success in Appalachia?

**An analysis of 36,938 SBA 7(a) loans in Ohio, FY2000–FY2015**

**Short answer:** *when* a loan was made mattered far more than *where* or *to whom*. Loans approved just before the 2008 recession charged off at about 28%, compared with 5–8% for loans made after FY2010. Appalachian Ohio's loans performed the same as the rest of the state.

📓 [Notebook](notebooks/sba_appalachia_loans.ipynb) · 📊 [Tableau dashboard](https://public.tableau.com/app/profile/cooper.schagel/viz/OhioSBA7aLoanOutcomesFY2000-2015/OhioSBALoanOutcomes) · 📗 [Excel check](excel/excel_check.xlsx)

---

## Question

1. What factors predict whether an SBA 7(a) loan is **paid in full or charged off**?
2. Do default rates differ between **Appalachian and non-Appalachian** Ohio counties, or by ARC economic status?
3. How do default rates vary by **industry, loan size, business age, loan program, and approval year**?

## Data

- **SBA 7(a) FOIA loan data** (data.sba.gov, as of Sept 30, 2026): every 7(a) loan approved FY2000–FY2019. Filtered to Ohio projects approved FY2000–FY2015 with a final outcome: **36,938 loans, 5,787 charge-offs (15.7%)**.
- **ARC County Economic Status, FY2027** (arc.gov): labels 32 of Ohio's 88 counties as Appalachian (3 Distressed, 13 At-Risk, 14 Transitional, 2 Competitive), joined on county name. All 88 counties matched.

## Method

Python (Pandas, Matplotlib/Seaborn, scikit-learn) → cleaning and feature engineering → 7 exploratory charts → baseline, logistic regression and random forest models, using a **time-based split** (train FY2000–2011, test FY2012–2015) → Tableau dashboard → Excel cross-check (all 21 industry × region rates match Python exactly).

## Key findings

1. **Timing dominates.** Loans approved in FY2006 and FY2007 charged off at **27.8%** and **27.7%**, compared with **5.3%–8.4%** for FY2010–FY2015 loans. Adding approval year to a model raises its AUC from 0.646 to **0.718**.
2. **No Appalachian penalty.** Appalachian Ohio charged off at **15.6%** (n=4,495) vs. **15.7%** (n=32,443) for the rest of the state (p = 0.96). The gap stays within 1.2 points inside every major loan program and every era. ARC status groups range from 14.8% to 17.7%, with no distressed-to-competitive pattern.
3. **Industry, business age and program matter, modestly.** Restaurants/hotels (**19.2%**) and retail (**19.1%**) charge off at about twice the rate of health care (**9.1%**). New businesses and startups charge off at **18.4%** vs. **14.6%** for existing ones. The discontinued **Community Express** pilot charged off at **39.4%**.
4. **Default is hard to predict from approval-time data.** On future loans (FY2012–15), the random forest reached **ROC AUC 0.555** and logistic regression **0.529**, only slightly better than a coin flip (0.5). Always predicting "no default" scores 93.7% accuracy but catches no defaults, which shows why accuracy is the wrong metric here.
5. **Caught a data-leakage trap.** Loan term looked like the best predictor. A check showed that only **8%** of charged-off loans have a standard term, compared with **81%** of paid-in-full and **92%** of never-disbursed loans, which means the field is rewritten after default. Leaving it in would have inflated AUC to **0.949**.

| Model (test: FY2012–2015) | Accuracy | ROC AUC | Precision | Recall |
|---|---|---|---|---|
| Baseline: always "no default" | 0.937 | 0.500 | 0.000 | 0.000 |
| Logistic regression (balanced) | 0.545 | 0.529 | 0.070 | 0.503 |
| Random forest (balanced) | 0.709 | 0.555 | 0.072 | 0.304 |

## Limitations

- **SBA 7(a) loans are not all small-business lending.** They are government-guaranteed loans to businesses that often couldn't get conventional credit.
- **ARC labels are from FY2027**, applied to loans made in 2000–2015. A county's status at the time of the loan may have differed.
- **Survivorship:** still-active loans are excluded. They are at most 3.2% of any year's loans (FY2015), so the bias is small.
- **Data-quality issues handled:** loan term rewritten after default (excluded); `BusinessAge` coding changed around FY2004 (collapsed to new / existing / unanswered); `JobsSupported` is often 0, likely meaning unreported; interest rate is missing before FY2009 (excluded).
- **County matching:** 2 loans with a blank county were dropped. County is the *project* county, not necessarily where the owner lives.
- **Correlation is not causation.** For example, restaurants default more often, but that doesn't mean being a restaurant causes default.

## Reproduce

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
jupyter notebook notebooks/sba_appalachia_loans.ipynb   # the first run downloads ~575 MB of raw data
python scripts/build_excel_check.py                     # rebuilds the Excel check workbook
```

The notebook also runs in **Google Colab**: upload it and run all cells. It mounts Google Drive and saves into `MyDrive/sba-appalachia-loans/`.

## Repository

```
notebooks/sba_appalachia_loans.ipynb   full analysis, runs top to bottom
data/processed/clean_loans.csv          one row per loan, no leakage columns
data/processed/key_numbers.json         every number quoted above
figures/                                all charts (PNG)
tableau/                                dashboard data + TABLEAU_GUIDE.md
excel/excel_check.xlsx                  Excel formulas vs. Python results
scripts/build_excel_check.py            builds the Excel check
```

*Raw SBA files (data/raw/) are not committed because of their size; the notebook downloads them.*
