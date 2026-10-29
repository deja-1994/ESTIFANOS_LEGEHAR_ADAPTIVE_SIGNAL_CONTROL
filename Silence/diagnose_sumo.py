
from pathlib import Path
import os
import shutil
import subprocess
import xml.etree.ElementTree as ET

# This script should be saved inside the Silence folder.
BASE = Path(__file__).resolve().parent

CONFIG = BASE / "Silence.sumocfg"
NETWORK = BASE / "Silence.net.xml"
ROUTES = BASE / "Silence.rou.xml"
ADDITIONAL = BASE / "Silence.add.xml"
OUTPUT = BASE / "output"

print("=" * 65)
print("SUMO DIAGNOSTIC CHECK")
print("Working folder:", BASE)
print("=" * 65)

# 1. Check expected files
files = [CONFIG, NETWORK, ROUTES, ADDITIONAL]

for file in files:
    print(
        f"{'FOUND' if file.is_file() else 'MISSING'}: "
        f"{file.name}"
    )

if not CONFIG.is_file():
    raise SystemExit(
        "\nSTOP: Silence.sumocfg was not found in this folder."
    )

# 2. Check XML syntax
print("\n--- XML SYNTAX CHECK ---")

for file in files:
    if not file.is_file():
        continue

    try:
        ET.parse(file)
        print(f"XML OK: {file.name}")
    except ET.ParseError as exc:
        print(f"XML ERROR: {file.name}: {exc}")
    except Exception as exc:
        print(f"READ ERROR: {file.name}: {exc}")

# 3. Check file references inside sumocfg
print("\n--- CONFIGURATION REFERENCES ---")

try:
    root = ET.parse(CONFIG).getroot()

    for tag in ["net-file", "route-files", "additional-files"]:
        element = root.find(f".//{tag}")

        if element is None:
            print(f"MISSING CONFIG ENTRY: {tag}")
            continue

        value = element.get("value", "")
        print(f"{tag}: {value}")

        for name in value.split(","):
            name = name.strip()
            if not name:
                continue

            referenced = Path(name)
            if not referenced.is_absolute():
                referenced = BASE / referenced

            print(
                "  ",
                "FOUND" if referenced.exists() else "MISSING",
                referenced
            )

except Exception as exc:
    print("Could not inspect configuration:", exc)

# 4. Check output directory
print("\n--- OUTPUT DIRECTORY ---")
print("Exists:", OUTPUT.is_dir())

if not OUTPUT.is_dir():
    print("Creating output directory...")
    OUTPUT.mkdir(parents=True, exist_ok=True)

# 5. Locate SUMO command-line executable
print("\n--- SUMO EXECUTABLE ---")

sumo_exe = shutil.which("sumo")

if not sumo_exe:
    sumo_home = os.environ.get("SUMO_HOME")

    if sumo_home:
        candidate = Path(sumo_home) / "bin" / "sumo.exe"
        if candidate.is_file():
            sumo_exe = str(candidate)

if not sumo_exe:
    candidates = [
        Path(r"C:\Program Files (x86)\Eclipse\Sumo\bin\sumo.exe"),
        Path(r"C:\Program Files\Eclipse\Sumo\bin\sumo.exe"),
    ]

    for candidate in candidates:
        if candidate.is_file():
            sumo_exe = str(candidate)
            break

if not sumo_exe:
    print("SUMO executable NOT FOUND.")
    print("The XML checks above are still useful.")
    print("Find sumo.exe on your computer and add its path.")
    raise SystemExit(1)

print("SUMO executable:", sumo_exe)

# 6. Run a short command-line test without the GUI
print("\n--- COMMAND-LINE SIMULATION TEST ---")
print("Testing up to 300 simulation seconds.")
print("Wall-clock timeout: 60 seconds.")

command = [
    sumo_exe,
    "-c", str(CONFIG),
    "--end", "300",
    "--no-step-log", "true",
]

print("Command:", subprocess.list2cmdline(command))

try:
    result = subprocess.run(
        command,
        cwd=str(BASE),
        capture_output=True,
        text=True,
        timeout=60,
        errors="replace",
    )

    print("\nSUMO RETURN CODE:", result.returncode)

    print("\n--- SUMO OUTPUT ---")
    print(result.stdout[-12000:] if result.stdout else "(no standard output)")

    print("\n--- SUMO ERRORS / WARNINGS ---")
    print(result.stderr[-12000:] if result.stderr else "(no standard error)")

    if result.returncode == 0:
        print("\nTEST RESULT: SUMO command-line test completed successfully.")
    else:
        print("\nTEST RESULT: SUMO exited with an error.")

except subprocess.TimeoutExpired as exc:
    print("\nTEST RESULT: Process exceeded the 60-second limit.")
    print("This does NOT by itself prove that the network is invalid.")
    if exc.stdout:
        print("Partial output:", str(exc.stdout)[-6000:])
    if exc.stderr:
        print("Partial errors:", str(exc.stderr)[-6000:])

except Exception as exc:
    print("\nTEST COULD NOT RUN:", repr(exc))
