"""Build the fully offline Windows bundle: app source + embedded Python + all packages.

Run on any machine with internet (once):   python build_offline.py
Output: dist/arch_flow_windows_offline.zip   (unzip anywhere, double-click run_windows.bat; no install, no internet)

Steps: download the official embeddable Python (checked against a pinned SHA-256), install the pinned packages as
Windows wheels into it, prune caches/tests/unused assets, point python at the app folder, zip it.
Simulation only: this script downloads from python.org and PyPI at BUILD time; the app itself calls nothing external.
"""
import hashlib
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).parent
PY_VERSION = "3.13.14"
PY_URL = f"https://www.python.org/ftp/python/{PY_VERSION}/python-{PY_VERSION}-embed-amd64.zip"
PY_SHA256 = "90b4e5b9898b72d744650524bff92377c367f44bd5fbd09e3148656c080ad907"
PY_TAG = "313"
APP_FILES = ["app.py", "flow_engine.py", "block_diagram.py", "topology_diagram.py", "scopes.py", "allocation_diagram.py",
             "instances_diagram.py", "viewer.py", "mobile.py", "bundle.py", "requirements.txt", "run_windows.bat", "README.md", "REVIEW.md",
             "DEPLOYMENT_OPTIONS.md", "DEPLOY.md", ".streamlit/config.toml"]
PRUNE_DIRS = ["streamlit/.agents", "bin", "etc", "share", "pyarrow/include", "pyarrow/src", "pyarrow/parquet", "pyarrow/substrait",
              "numpy/_core/include", "pandas/tests", "pydeck", "pydeck-0.9.3.dist-info"]
# Optional parts this app never uses (tables and the data editor need only the Arrow core): Flight, S3/GCS/HDFS/Azure
# filesystems, Parquet, Substrait, build-time import libraries and headers, and Pillow's AVIF codec.
PRUNE_GLOBS = ["pyarrow/*flight*", "pyarrow/*_s3fs*", "pyarrow/*_gcsfs*", "pyarrow/*_hdfs*", "pyarrow/*_azurefs*",
               "pyarrow/*parquet*", "pyarrow/arrow_s3*", "pyarrow/*.lib", "pyarrow/*.pxd", "pyarrow/*.pxi", "pyarrow/*.h",
               "PIL/_avif*"]
START = ("Run on Windows (no install needed)\r\n"
         "1. Unzip this folder anywhere you can write to (a short path such as C:\\arch_flow_app is safest).\r\n"
         "2. Double-click run_windows.bat. A console window opens and your browser opens the app.\r\n"
         "3. Close the console window to stop.\r\n"
         "\r\nNothing is installed and no internet is used: Python and every package are inside the runtime folder.\r\n"
         "If Windows SmartScreen warns about the .bat or python.exe, choose More info > Run anyway.\r\n"
         "Simulation only: no cloud, API-management, ERP or data-platform system is called.\r\n"
         "Proposed design for evaluation; not an approved architecture.\r\n")


def build(out_dir: Path) -> Path:
    work = Path(tempfile.mkdtemp(prefix="afo_"))
    try:
        dl = work / "py.zip"
        urllib.request.urlretrieve(PY_URL, dl)
        got = hashlib.sha256(dl.read_bytes()).hexdigest()
        if got != PY_SHA256:
            raise SystemExit(f"Python download hash mismatch: {got}")
        rt = work / "runtime"
        zipfile.ZipFile(dl).extractall(rt)
        (rt / f"python{PY_TAG}._pth").write_text(f"python{PY_TAG}.zip\n.\nLib\\site-packages\n..\nimport site\n")
        sp = rt / "Lib" / "site-packages"
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check", "--target", str(sp),
                               "--only-binary=:all:", "--platform", "win_amd64", "--python-version", PY_VERSION.rsplit(".", 1)[0],
                               "--implementation", "cp", "-r", str(ROOT / "requirements.txt")])
        for rel in PRUNE_DIRS:
            shutil.rmtree(sp / rel, ignore_errors=True)
        for pat in PRUNE_GLOBS:
            for f in sp.glob(pat):
                shutil.rmtree(f, ignore_errors=True) if f.is_dir() else f.unlink()
        for d in list(sp.rglob("__pycache__")) + [p for p in sp.rglob("*") if p.is_dir() and p.name in ("tests", "test")]:
            shutil.rmtree(d, ignore_errors=True)
        out_dir.mkdir(exist_ok=True)
        target = out_dir / "arch_flow_windows_offline.zip"
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for rel in APP_FILES:
                data = (ROOT / rel).read_bytes()
                if rel == "run_windows.bat":
                    data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
                z.writestr(zipfile.ZipInfo(f"arch_flow_app/{rel}", (2026, 1, 1, 0, 0, 0)), data, compress_type=zipfile.ZIP_DEFLATED)
            z.writestr(zipfile.ZipInfo("arch_flow_app/START_HERE.txt", (2026, 1, 1, 0, 0, 0)), START.encode("utf-8"))
            for p in sorted(rt.rglob("*")):
                if p.is_file():
                    z.write(p, "arch_flow_app/runtime/" + p.relative_to(rt).as_posix())
        return target
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    t = build(ROOT / "dist")
    b = t.read_bytes()
    print(f"{t}  {len(b) / 1048576:.1f} MB  sha256 {hashlib.sha256(b).hexdigest()}")
