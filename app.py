import os
from flask import Flask, jsonify, render_template, request

from db import add_submission, get_submissions, init_db

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.post("/api/submissions")
def create_submission():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    message = (data.get("message") or "").strip()

    if not name or not message:
        return jsonify(error="Name and message are required."), 400

    try:
        init_db()
        submission = add_submission(name, message)
        return jsonify(submission), 201
    except Exception as error:
        return jsonify(error=f"Database unavailable: {error}"), 503


@app.get("/api/submissions")
def list_submissions():
    try:
        init_db()
        return jsonify(get_submissions())
    except Exception as error:
        return jsonify(error=f"Database unavailable: {error}"), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)
