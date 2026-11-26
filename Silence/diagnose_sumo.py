from pathlib import Path
import os
import shutil
import subprocess
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parent
CONFIG = BASE / "Silence.sumocfg"
NETWORK = BASE / "Silence.net.xml"
ROUTES = BASE / "Silence.rou.xml"
ADDITIONAL = BASE / "Silence.add.xml"
OUTPUT = BASE / "output"

print("=" * 65)
print("SUMO TRUTH MODE: ERROR & FIXED-TIME VALIDATION CHECK")
print("Working folder:", BASE)
print("=" * 65)

# 1. File existence check
for file in [CONFIG, NETWORK, ROUTES, ADDITIONAL]:
    print(f"{'FOUND' if file.is_file() else 'MISSING'}: {file.name}")

if not CONFIG.is_file():
    raise SystemExit("\nSTOP: Silence.sumocfg not found.")

# 2. XML syntax check
print("\n--- XML SYNTAX CHECK ---")
for file in [CONFIG, NETWORK, ROUTES, ADDITIONAL]:
    try:
        ET.parse(file)
        print(f"XML OK: {file.name}")
    except Exception as exc:
        print(f"XML ERROR: {file.name}: {exc}")

# 3. Output directory setup
OUTPUT.mkdir(parents=True, exist_ok=True)

# 4. Locate SUMO executable
sumo_exe = shutil.which("sumo") or os.environ.get("SUMO_HOME") and str(Path(os.environ["SUMO_HOME"]) / "bin" / "sumo.exe")
if not sumo_exe:
    for candidate in [Path(r"C:\Program Files\Eclipse\Sumo\bin\sumo.exe"), Path(r"C:\Program Files (x86)\Eclipse\Sumo\bin\sumo.exe")]:
        if candidate.is_file():
            sumo_exe = str(candidate)
            break

if not sumo_exe:
    raise SystemExit("\nSUMO executable NOT FOUND. Add sumo to your PATH.")

print("\nSUMO executable:", sumo_exe)

# 5. Run Fixed-Time Validation Test (3600s)
print("\n--- RUNNING FIXED-TIME VALIDATION TEST ---")
command = [
    sumo_exe,
    "-c", str(CONFIG),
    "--end", "3600",
    "--no-step-log", "true",
    "--tripinfo-output", str(OUTPUT / "tripinfo_fixed.xml"),
    "--summary", str(OUTPUT / "summary_fixed.xml")
]

result = subprocess.run(command, cwd=str(BASE), capture_output=True, text=True, errors="replace")
print("SUMO Return Code:", result.returncode)

if result.returncode == 0:
    print("\nVALIDATION TEST SUCCESS: Fixed-time simulation completed cleanly.")
    print(f"Metrics saved to: {OUTPUT}")
else:
    print("\nVALIDATION TEST ERROR:")
    print(result.stderr[-4000:])