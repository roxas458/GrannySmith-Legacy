"""Align and sign a locally rebuilt APK using installed Android SDK tools."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

def run(*args):
    subprocess.run([str(x) for x in args], check=True)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path, help="Rebuilt unsigned APK")
    p.add_argument("output", type=Path)
    p.add_argument("--keystore", required=True, type=Path)
    p.add_argument("--alias", required=True)
    p.add_argument("--build-tools", required=True, type=Path)
    a = p.parse_args()
    if a.input.resolve() == a.output.resolve() or a.output.exists():
        p.error("Output must be a new file")
    for f in (a.input, a.keystore):
        if not f.is_file():
            p.error(f"Missing file: {f}")
    suffix = ".exe" if os.name == "nt" else ""
    align = a.build_tools / ("zipalign" + suffix)
    signer = a.build_tools / ("apksigner.bat" if os.name == "nt" else "apksigner")
    for f in (align, signer):
        if not f.is_file():
            p.error(f"Missing SDK tool: {f}")
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        aligned = Path(tmp) / "aligned.apk"
        signed = Path(tmp) / "signed.apk"
        run(align, "-P", "16", "-f", "4", a.input, aligned)
        run(signer, "sign", "--ks", a.keystore, "--ks-key-alias", a.alias,
            "--out", signed, aligned)
        run(signer, "verify", "--verbose", signed)
        run(align, "-c", "-P", "16", "4", signed)
        with a.output.open("xb") as out, signed.open("rb") as src:
            shutil.copyfileobj(src, out)

if __name__ == "__main__":
    main()
