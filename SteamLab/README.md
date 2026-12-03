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

## Development checklist

- [x] Separate SI conversion, validation, engine, desktop interface and diagrams.
- [x] Five required phases, quality indicator, history, CSV and explanatory notes.
- [x] Automated test cases supplied.
- [x] Execute automated tests (29 passed with Python 3.12 and installed dependencies).
- [ ] Check the desktop workflow on a Python installation with Tcl/Tk support.
- [ ] Verify numeric accuracy against independently sourced steam tables and record citations and errors.
- [ ] Obtain professor approval for CoolProp and complete final report with actual evidence.
