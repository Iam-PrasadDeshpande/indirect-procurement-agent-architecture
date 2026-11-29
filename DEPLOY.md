# Deploying and running the app

Simulation only: the app calls no cloud, API-management, ERP or data-platform system, so it needs no secrets and no network access beyond serving the page.

## 1. Host on Streamlit Community Cloud
Prerequisite: this repository on GitHub (private is fine) and a Streamlit Community Cloud account signed in with the same GitHub account.

1. Open https://share.streamlit.io and choose **Create app**, then **Deploy a public app from GitHub** (or the equivalent for a private repo; authorise Streamlit to read the repo when asked).
2. Repository: `Iam-PrasadDeshpande/indirect-procurement-agent-architecture`. Branch: `main`. Main file path: `app.py`.
3. **Advanced settings**: choose Python 3.12 (3.10 or newer works). No secrets to add.
4. Deploy. The first build installs `requirements.txt` (about a minute). Updates redeploy automatically on every push to `main`.
5. **Sharing**: this is a draft design. In the app's *Settings > Sharing*, restrict viewing to specific people instead of leaving it public, unless you intend it to be public.

### Behaviour on the hosted app
- **Saved board is not durable.** *Save board* writes `board_state.json` on the app's own disk. On Community Cloud that disk is temporary (cleared on restart, redeploy or sleep) and shared by all viewers. Use **Download JSON** to keep a board, and load it into a local copy if needed.
- Apps that get no traffic go to sleep and wake on the next visit.
- The "Run it on your laptop (Windows)" panel builds the bundle on the fly from the repository files, so the hosted download is always the same version as the hosted app.

## 2. Run on a Windows laptop
Use the bundle from the app's **Run it on your laptop (Windows)** panel (about 36 KB), or `python bundle.py` in the repository, which writes `dist/arch_flow_windows.zip`.

1. Install Python 3.10+ from python.org (tick *Add python.exe to PATH*) if it is not installed.
2. Unzip anywhere, then double-click `run_windows.bat`.
3. First launch creates an environment and installs packages (about a minute, internet needed). The app opens at http://localhost:8501. Close the console window to stop.
4. Change the port with `set PORT=8600` before running the file.

Notes
- The environment is created in `%LOCALAPPDATA%\arch_flow_venv`, not next to the unzipped files, because the packages contain deep folders and Windows limits paths to 260 characters. Delete that folder to reset.
- The SHA-256 shown in the panel lets you confirm the download matches.
- Saved boards on a laptop are written to `board_state.json` next to `app.py` and persist.

## 3. Run from source (any OS)
```
python -m venv .venv
.venv\Scripts\activate          (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
streamlit run app.py
```

## 4. Before wider sharing
- The content is a proposed design for evaluation, not an approved architecture; keep that wording on anything you circulate.
- Re-run the name scan against your own list of organisation, people and internal platform names. The scan in this repository only covers personal names and emails.
- Product-behaviour statements in `DEPLOYMENT_OPTIONS.md` and SAP API names in `REVIEW.md` must be verified against vendor documentation and the target S/4HANA release.

## 5. Mobile app view
Phones get a separate mobile layout automatically (detected from the browser's user agent): a bottom tab bar (Home, Flow, Diagrams, Board, More), a one-step-at-a-time flow player with a thumb-reach Back / Next / Approve / Reject bar, a pinch-zoom diagram viewer, and card-based boards instead of grids.
- Force a view with `?view=mobile` or `?view=desktop` on the URL; the choice is remembered for the session. Menu (desktop) and More (mobile) have a switch button.
- Open a page directly with `?page=flow` (also `home`, `diag`, `board`, `more`; desktop: `review`, `align`, `dec`).
- On a phone, use the browser's *Add to Home Screen* to open it full screen like an app.
- Tablets (iPad) get the desktop layout.
