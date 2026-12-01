# Career Pivot Simulator

## Windows quick start (recommended)
1. Extract the ZIP completely.
2. Open the extracted `Career_Pivot_Simulator_Ready` folder.
3. Double-click **START_CAREER_SIMULATOR.bat**.
4. Wait for package installation and the server to start.
5. Open http://127.0.0.1:5000 in your browser.
6. Keep the black Command Prompt window open while using the app. Press Ctrl+C to stop it.

The launcher automatically creates a local `.venv` environment, installs `requirements.txt`,
and starts the correct entry point (`run.py`). You do not need to activate the environment
manually or run `app.py`.

## Manual PowerShell start
Run these commands from the folder that contains both `requirements.txt` and `run.py`:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

Then open http://127.0.0.1:5000.

## Important
- Do not run `py app.py`; this project starts with `run.py`.
- If PowerShell says `requirements.txt` cannot be found, you are in the wrong folder.
  Run `Get-ChildItem` and `cd` into the folder where `requirements.txt` and `run.py` are visible.
- Extract the ZIP using **Extract All**. Do not run the project from inside the ZIP preview.
- The `.venv` folder is created locally on the first launch and should not be shared.
