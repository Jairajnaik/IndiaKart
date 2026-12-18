# IndiaKart | Analyst handover

Open the PBIX in Power BI Desktop. Each tab has a slicer. Annotations describe the complete period and remain fixed. The underlying Power Query tables contain embedded aggregate snapshots. Refresh reloads those snapshots. For revised inputs, regenerate the project as described below. The product chart filters the overall top ten. The map covers the ten largest delivery states overall. SQL/Q07.csv provides the figures if mapping is unavailable.

## Reproduce the work

Keep the original eight * DA.csv files in the folder immediately above IndiaKart. Run these commands from IndiaKart with Python 3.10+, pandas 2.2, NumPy, Matplotlib and ReportLab installed.

    python build.py
    python power.py
    python report.py

build.py runs clean.py, kpi.py and eda.py, loads typed tables into temporary SQLite, executes Analysis.sql and checks SQL totals against pandas. The SQL uses ISO dates and the derived month field. Q01 through Q12 follow the supplied business questions. Q13 checks KPIs, Q14 ranks cities and Q15 reconciles requests. For new datasets, review written observations, thresholds and report narrative before release. Open the regenerated PBIP in Power BI Desktop, refresh and save a new PBIX. Keep its Report and SemanticModel directories together.

## Reading the figures

- June 24, 2023 through June 23, 2025 spans 25 calendar buckets. Both June endpoints are partial.
- Category mix uses recorded delivered lines. An order in two categories counts once in each for request exposure. There is no returned product key.
- Lifetime spending comes from the customer profiles. The cohort grid counts orders, not distinct repeat buyers. Future months are blank.
- The inventory fill benchmark uses the In Stock label only. Low Stock and Out of Stock are excluded.
- No personal contact fields are needed to view the report. The original CSVs are excluded from the submission.
