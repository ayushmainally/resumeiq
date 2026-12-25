"""
ResumeIQ - Step 3: the website + backend.
Run:  py app.py     then open  http://127.0.0.1:5000
"""
import io
import json
import sqlite3
from datetime import datetime

from flask import Flask, jsonify, render_template, request
from pypdf import PdfReader

import ocr
from analyzer import TRAINED_JOBS, analyze
from skills_data import JOB_SKILLS, NEW_JOBS

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB upload limit
DB = "history.db"


def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


with db() as con:  # saved history lives in this small file
    con.execute("""CREATE TABLE IF NOT EXISTS analyses (
        id INTEGER PRIMARY KEY AUTOINCREMENT, created TEXT, filename TEXT,
        best_job TEXT, best_percent REAL, desired TEXT, desired_match INTEGER,
        score INTEGER, result TEXT)""")


def read_resume(file, pasted):
    """Get plain text from a PDF, a .txt file, or pasted text."""
    if file and file.filename:
        name = file.filename.lower()
        data = file.read()
        if name.endswith(".pdf"):
            text = "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(data)).pages)
            if len(text.strip()) < 80 and ocr.available():  # a scan or picture: read it with OCR
                text = ocr.text_from_pdf(data)
            return text
        if name.endswith((".png", ".jpg", ".jpeg")):
            if not ocr.available():
                raise ValueError("Reading photos needs OCR, which is not installed here. Upload a PDF or paste the text.")
            return ocr.text_from_image(data)
        if name.endswith(".txt"):
            return data.decode("utf-8", errors="ignore")
        raise ValueError("Please upload a PDF, a photo (PNG or JPG) or a .txt file.")
    return pasted or ""


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/jobs")
def jobs():
    return jsonify(trained=sorted(j for j in JOB_SKILLS if j in TRAINED_JOBS),
                   new=sorted(NEW_JOBS), ocr=ocr.available())


@app.route("/api/job-skills")
def job_skills():
    return jsonify(JOB_SKILLS)


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    desired = request.form.get("desired") or None
    if desired and desired not in JOB_SKILLS:
        return jsonify(error="Unknown job selected."), 400
    try:
        text = read_resume(request.files.get("file"), request.form.get("text"))
    except ValueError as e:
        return jsonify(error=str(e)), 400
    except Exception:
        return jsonify(error="Could not open that file. Try another PDF or paste the text."), 400
    if len(text.strip()) < 80:
        return jsonify(error="Could not find enough text. If it is a scan or photo, try a clearer one or paste the text instead."), 400

    result = analyze(text, desired)
    filename = (request.files.get("file").filename if request.files.get("file") else "Pasted text") or "Pasted text"
    top = result["top3"][0]
    with db() as con:  # we save results only, never the resume text
        cur = con.execute(
            "INSERT INTO analyses (created, filename, best_job, best_percent, desired, desired_match, score, result) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (datetime.now().strftime("%d %b %Y, %I:%M %p"), filename, top["job"], top["percent"], desired,
             result["desired"]["match"] if result["desired"] else None, result["score"]["score"], json.dumps(result)))
    return jsonify(result=result, id=cur.lastrowid, filename=filename)


@app.route("/api/history")
def history():
    rows = db().execute("SELECT id, created, filename, best_job, best_percent, desired, desired_match, score "
                        "FROM analyses ORDER BY id DESC LIMIT 100").fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/api/history/<int:item_id>")
def history_item(item_id):
    row = db().execute("SELECT * FROM analyses WHERE id=?", (item_id,)).fetchone()
    if not row:
        return jsonify(error="Not found"), 404
    return jsonify(result=json.loads(row["result"]), filename=row["filename"], id=row["id"])


@app.route("/api/metrics")
def metrics():
    m = json.load(open("metrics.json"))
    con = db()
    m["analyses"] = con.execute("SELECT COUNT(*) FROM analyses").fetchone()[0]
    m["avg_score"] = round(con.execute("SELECT AVG(score) FROM analyses").fetchone()[0] or 0)
    m["top_desired"] = [list(r) for r in con.execute(
        "SELECT desired, COUNT(*) c FROM analyses WHERE desired IS NOT NULL "
        "GROUP BY desired ORDER BY c DESC LIMIT 5")]
    return jsonify(m)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
