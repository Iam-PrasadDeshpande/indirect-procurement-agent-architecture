"""Build the small Windows bundle (source + launcher only; no venv, no images).

Used by the app's download button and from the command line:  python bundle.py
Deterministic: fixed timestamps and ordering, so the SHA-256 is stable for the same sources.
"""
import hashlib
import io
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).parent
FILES = ["app.py", "flow_engine.py", "block_diagram.py", "topology_diagram.py", "scopes.py", "allocation_diagram.py", "instances_diagram.py", "viewer.py", "mobile.py", "bundle.py",
         "requirements.txt", "run_windows.bat", "README.md", "REVIEW.md", "DEPLOYMENT_OPTIONS.md", "DEPLOY.md",
         ".streamlit/config.toml"]
NAME = "arch_flow_windows.zip"
START = ("Run on Windows\r\n"
         "1. Install Python 3.10 or newer from python.org (tick 'Add python.exe to PATH') if not installed.\r\n"
         "2. Unzip this folder anywhere you can write to.\r\n"
         "3. Double-click run_windows.bat. First launch installs packages (internet needed, about a minute).\r\n"
         "4. The browser opens at http://localhost:8501. Close the console window to stop.\r\n"
         "\r\nSimulation only: no cloud, API-management, ERP or data-platform system is called.\r\n"
         "Proposed design for evaluation; not an approved architecture.\r\n")


def build_zip() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for rel in FILES:
            p = ROOT / rel
            if p.exists():
                zi = zipfile.ZipInfo(f"arch_flow_app/{rel}", (2026, 1, 1, 0, 0, 0))
                zi.compress_type, zi.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
                data = p.read_bytes()
                if rel == "run_windows.bat":
                    data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
                z.writestr(zi, data, compresslevel=9)
        zi = zipfile.ZipInfo("arch_flow_app/START_HERE.txt", (2026, 1, 1, 0, 0, 0))
        z.writestr(zi, START.encode("utf-8"), compresslevel=9)
    return buf.getvalue()


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


if __name__ == "__main__":
    out = ROOT / "dist"
    out.mkdir(exist_ok=True)
    data = build_zip()
    (out / NAME).write_bytes(data)
    print(f"{out / NAME}  {len(data) / 1024:.0f} KB  sha256 {sha256(data)}")
    sys.exit(0)
