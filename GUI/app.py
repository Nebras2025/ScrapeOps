import csv
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from datetime import datetime
from pathlib import Path
 
from flask import Flask, jsonify, render_template, request, send_file
 
from downloads import downloads_dir
 
BASE = Path(__file__).resolve().parent
NOTEBOOK = BASE / "_scraper.ipynb"
OUTPUT_NAME = "countries_raw.csv"  # written by the notebook's last cell
TIMEOUT = 180  # seconds
 
app = Flask(__name__)
lock = threading.Lock()
state = {"state": "idle", "message": "Ready."}
 
 
def update(**values):
    with lock:
        state.update(values)
 
 
def run_scraper():
    started = datetime.now()
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as work:
            log = []
            process = subprocess.Popen(
                [sys.executable, str(BASE / "runner.py"), str(NOTEBOOK)],
                cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace",
                env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            )
            timer = threading.Timer(TIMEOUT, process.kill)
            timer.start()
            try:
                for line in process.stdout:
                    if line.startswith("STAGE:"):
                        update(message=line[6:].strip())
                    else:
                        log.append(line.rstrip())
                process.wait()
            finally:
                timed_out = not timer.is_alive()
                timer.cancel()
 
            if process.returncode != 0:
                app.logger.error("Scraper failed:\n%s", "\n".join(log))
                if timed_out:
                    raise RuntimeError(f"The scraper took longer than {TIMEOUT} seconds.")
                errors = [x for x in log if "Error" in x or "Exception" in x]
                reason = errors[-1] if errors else "see the terminal for details"
                raise RuntimeError(f"Scraper failed: {reason}")
 
            source = Path(work) / OUTPUT_NAME
            if not source.exists():
                raise RuntimeError(f"The scraper finished without creating {OUTPUT_NAME}.")
            with source.open(newline="", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            if not rows:
                raise RuntimeError("The scraper returned no countries.")
 
            folder = downloads_dir()
            folder.mkdir(parents=True, exist_ok=True)
            target = folder / f"countries_{started:%Y-%m-%d_%H-%M-%S}.csv"
            partial = target.with_suffix(".csv.part")
            shutil.copyfile(source, partial)
            os.replace(partial, target)  # the final name only ever holds a whole file
 
        update(state="done", message="Done. File saved to Downloads.", rows=rows,
               filename=target.name, path=str(target),
               seconds=round((datetime.now() - started).total_seconds(), 1))
    except Exception as error:
        app.logger.error("%s", error)
        update(state="error", message=str(error))
 
 
@app.get("/")
def index():
    return render_template("index.html")
 
 
@app.post("/api/run")
def run():
    # A custom header stops other websites from starting the scraper.
    if request.headers.get("X-Requested-With") != "scraper-ui":
        return jsonify(message="Request not allowed."), 403
    with lock:
        if state["state"] == "running":
            return jsonify(message="The scraper is already running."), 409
        state.clear()
        state.update(state="running", message="Starting the scraper...")
    threading.Thread(target=run_scraper, daemon=True).start()
    return jsonify(message="Started."), 202
 
 
@app.get("/api/status")
def status():
    with lock:
        return jsonify(state)
 
 
@app.get("/api/download")
def download():
    with lock:
        path = state.get("path")
    if not path or not Path(path).exists():
        return jsonify(message="No file yet. Run the scraper first."), 404
    return send_file(path, as_attachment=True)
 
 
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
 