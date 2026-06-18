@echo off
echo ============================================================
echo  ApexPlanet Task 2 - EDA and Business Intelligence
echo  Installing dependencies and running all analysis scripts
echo ============================================================

echo.
echo [1/3] Installing required Python packages...
pip install pandas numpy matplotlib seaborn scipy openpyxl --quiet

echo.
echo [2/3] Running EDA Analysis (Steps 1 and 3)...
python eda_analysis.py

echo.
echo [3/3] Running SQL Business Intelligence (Step 2)...
python sql_queries.py

echo.
echo ============================================================
echo  ALL DONE!
echo  - Plots saved in: .\plots\
echo  - Stats CSV: descriptive_statistics.csv
echo  - SQLite DB: apexplanet.db
echo  - Report: EDA_Report.md
echo ============================================================
pause
