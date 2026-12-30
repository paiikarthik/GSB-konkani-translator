from pathlib import Path
from flask import Flask, request, jsonify, render_template
from translator import translate
from threading import Lock
from database import init_db, save_feedback
import time
import os
import secrets

from functools import wraps
from database import get_all_feedback

app = Flask(__name__)
init_db()

ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")


def admin_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        auth = request.authorization

        if (
            ADMIN_PASSWORD
            and auth
            and auth.username == "admin"
            and secrets.compare_digest(
                auth.password or "",
                ADMIN_PASSWORD
            )
        ):
            return function(*args, **kwargs)

        return "Authentication required", 401, {
            "WWW-Authenticate": 'Basic realm="Admin Dashboard"'
        }

    return wrapper

app.json.ensure_ascii = False

translation_lock = Lock()


@app.route("/")
def home():
    css = Path(app.static_folder, "style.css").read_text(encoding="utf-8")
    return render_template("index.html", stylesheet=css)


@app.route("/translate", methods=["POST"])
def translate_text():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON"}), 400

    text = data.get("text", "")

    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "Enter English text"}), 400

    text = text.strip()

    if len(text) > 500:
        return jsonify({"error": "Text is too long"}), 400

    with translation_lock:

        start = time.perf_counter()

        result = translate(text)

        duration = time.perf_counter() - start

    return jsonify({
        "english": text,
        "konkani": result,
        "translation_time": round(duration, 4)
    })

@app.route("/feedback", methods=["POST"])
def feedback():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON"}), 400

    english = data.get("english", "")
    predicted = data.get("predicted_konkani", "")
    is_correct = data.get("is_correct")

    roman = data.get("corrected_roman", "")
    devanagari = data.get("corrected_devanagari", "")
    error_type = data.get("error_type", "")

    fields = [english, predicted, roman, devanagari, error_type]

    if not all(isinstance(field, str) for field in fields):
        return jsonify({"error": "Invalid text fields"}), 400

    if not english.strip() or not predicted.strip():
        return jsonify({"error": "Missing translation"}), 400

    if type(is_correct) is not int or is_correct not in [0, 1]:
        return jsonify({"error": "Invalid feedback"}), 400

    if is_correct == 0 and not (roman.strip() or devanagari.strip()):
        return jsonify({"error": "Enter corrected translation"}), 400

    feedback_id = save_feedback(
        english.strip(),
        predicted.strip(),
        is_correct,
        roman.strip(),
        devanagari.strip(),
        error_type.strip()
    )

    return jsonify({
        "message": "Feedback saved successfully",
        "feedback_id": feedback_id
    }), 201

@app.route("/admin")
@admin_required
def admin_dashboard():

        records = get_all_feedback()

        total = len(records)

        correct = sum(
            1 for row in records
            if row["is_correct"] == 1
        )

        incorrect = total - correct

        verified = sum(
            1 for row in records
            if row["verified"] == 1
        )

        return render_template(
            "admin.html",
            records=records,
            total=total,
            correct=correct,
            incorrect=incorrect,
            verified=verified
        )

    

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)