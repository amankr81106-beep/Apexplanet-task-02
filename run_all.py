"""
=============================================================================
  ApexPlanet Software Pvt. Ltd. — Task 2: EDA & Business Intelligence
  Script  : run_all.py
  Purpose : Master runner — executes all steps in order
  Author  : Data Analytics Intern
=============================================================================
  Usage:
      python run_all.py
=============================================================================
"""

import subprocess
import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
scripts  = ["eda_analysis.py", "sql_queries.py"]

def run(script):
    path = os.path.join(BASE_DIR, script)
    print(f"\n{'='*70}")
    print(f"  ▶  Running: {script}")
    print(f"{'='*70}\n")
    result = subprocess.run([sys.executable, path], capture_output=False)
    if result.returncode != 0:
        print(f"\n⚠  {script} exited with code {result.returncode}")
    else:
        print(f"\n✔  {script} completed successfully.")

for s in scripts:
    run(s)

print(f"\n{'='*70}")
print("  🎉  ALL STEPS COMPLETE")
print(f"  📁  Check './plots/' for all visualization images")
print(f"  📄  Check './descriptive_statistics.csv' for stats table")
print(f"  🗄️   SQLite DB saved as './apexplanet.db'")
print(f"{'='*70}\n")
