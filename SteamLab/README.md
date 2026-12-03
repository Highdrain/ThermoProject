# SteamLab

SteamLab is a desktop water/steam property calculator for the ENME 505 project. CoolProp's HEOS water model is provisional and requires professor approval. Results have not yet been validated against an independent steam table.

## Install and run

Install Python 3.10–3.13 with Tk support, then in a terminal in this folder:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python main.py
.\.venv\Scripts\python -m pytest
```

On other systems use `python3 -m venv .venv` and `.venv/bin/python`. Internet is needed to install dependencies; subsequent use is offline. See [user manual](docs/user_manual.md), [technical documentation](docs/technical_documentation.md), [validation template](docs/validation_report.md), and [report draft](docs/final_report.md).

## Web version and Vercel

The web version reuses the same calculation engine and does not require Tk. From this folder, install the requirements and run `python -m flask --app app run`, then visit `http://127.0.0.1:5000`. The desktop version still uses `python main.py`.

To deploy, import the repository into Vercel and set the **Root Directory** to `SteamLab`. Vercel detects the Flask `app` in `app.py`; `vercel.json` sends requests to it. Deploy using Vercel's normal Git or CLI workflow. Do not upload `.venv` or local Python installations. The web version offers calculation, output unit selection, examples, quality, explanatory notes, copy and CSV export. Desktop-only features such as diagrams and calculation history are not yet in the web version. The web service requires a network connection; a local web server can be used offline after dependencies are installed.

## Development checklist

- [x] Separate SI conversion, validation, engine, desktop interface and diagrams.
- [x] Five required phases, quality indicator, history, CSV and explanatory notes.
- [x] Automated test cases supplied.
- [x] Execute automated tests (29 passed with Python 3.12 and installed dependencies).
- [ ] Check the desktop workflow on a Python installation with Tcl/Tk support.
- [ ] Verify numeric accuracy against independently sourced steam tables and record citations and errors.
- [ ] Obtain professor approval for CoolProp and complete final report with actual evidence.
