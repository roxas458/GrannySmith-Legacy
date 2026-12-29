"""Collect device and game diagnostics using adb without changing the APK."""
import argparse
import subprocess
from pathlib import Path

PACKAGE = "com.mediocre.grannysmith"

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", default="adb")
    p.add_argument("--serial", required=True)
    p.add_argument("--output", type=Path, default=Path("work/runtime.txt"))
    a = p.parse_args()
    base = [a.adb, "-s", a.serial]
    commands = [
        ["shell", "getprop", "ro.build.version.sdk"],
        ["shell", "getprop", "ro.product.cpu.abilist"],
        ["shell", "getconf", "PAGE_SIZE"],
        ["shell", "dumpsys", "package", PACKAGE],
        ["shell", "dumpsys", "activity", "exit-info", PACKAGE],
        ["logcat", "-d", "-b", "crash", "-v", "threadtime"],
    ]
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open("x", encoding="utf-8") as out:
        for command in commands:
            result = subprocess.run(base + command, capture_output=True,
                                    text=True, errors="replace", timeout=60)
            out.write("\n$ " + " ".join(command) + "\n")
            out.write(result.stdout + result.stderr)
            out.write("\nexit=" + str(result.returncode) + "\n")
    print(a.output)
    print("Review diagnostics for personal information before sharing.")

if __name__ == "__main__":
    main()
