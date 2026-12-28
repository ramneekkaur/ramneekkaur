"""Builds the animated header for every month into assets/months/header-01.svg ... header-12.svg.

These are for the "The hill through the year" gallery in the README. They don't change from
month to month, so you only need to run this again if you change the artwork scripts.

    python3 scripts/build_months.py assets/months
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else "assets/months"
os.makedirs(OUT, exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    for m in range(1, 13):
        subprocess.run([sys.executable, os.path.join(HERE, "build_day.py"), tmp, str(m)], check=True, stdout=subprocess.DEVNULL)
        shutil.copy(os.path.join(tmp, "header.svg"), os.path.join(OUT, f"header-{m:02d}.svg"))
print("built 12 monthly headers in", OUT)
