@echo off
echo ============================================================
echo  ApexPlanet Task 2 - GitHub Upload Script
echo  Repo: https://github.com/amankr81106-beep/Apexplanet-task-02.git
echo ============================================================

cd /d "C:\Users\amank\OneDrive\Desktop\Task 01"

echo.
echo [Step 1] Checking git status...
git status

echo.
echo [Step 2] Setting remote origin (if not already set)...
git remote remove origin 2>nul
git remote add origin https://github.com/amankr81106-beep/Apexplanet-task-02.git
echo Remote set!

echo.
echo [Step 3] Staging all files...
git add .
echo Files staged!

echo.
echo [Step 4] Committing...
git commit -m "Task 2: Complete EDA and Business Intelligence - descriptive stats, SQL queries, multivariate analysis, visualizations, KPI dashboard and report"
echo Committed!

echo.
echo [Step 5] Setting branch to main...
git branch -M main

echo.
echo [Step 6] Pushing to GitHub...
git push -u origin main

echo.
echo ============================================================
echo  DONE! Check your repo at:
echo  https://github.com/amankr81106-beep/Apexplanet-task-02
echo ============================================================
pause
