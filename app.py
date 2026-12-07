import re
from pathlib import Path
from urllib.parse import urlencode

from flask import Flask, jsonify, request, send_from_directory

BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__, static_folder=None)
MAX_MESSAGE_LENGTH = 500

HEALTH_TERMS = re.compile(
    r"\b(?:health|medical|symptom|symptoms|doctor|clinic|medicine|medication|"
    r"treatment|disease|illness|pain|women|woman|girls|girl|female|"
    r"period|menstrual|menstruation|pregnan\w*|birth control|contracept\w*|"
    r"fertility|menopause|breast|ovary|ovarian|uterus|uterine|cervix|cervical|"
    r"vagina|vaginal|vulva|pcos|endometriosis|pap smear|mammogram|puberty|"
    r"breastfeeding|nursing|infection|vaccine|vaccination|nutrition|diet|"
    r"weight|exercise|mental health|anxiety|depression|urinary|uti|"
    r"osteoporosis|anemia|anaemia|thyroid|skin|acne|rash|discharge|"
    r"sexual health|wellness|self[- ]harm|suicid\w*)\b",
    re.IGNORECASE,
)

EMERGENCY_TERMS = re.compile(
    r"\b(?:chest pain|trouble breathing|difficulty breathing|shortness of breath|"
    r"can't breathe|cannot breathe|unconscious|fainting|seizure|overdose|poisoning|"
    r"suicid\w*|self[- ]harm)\b|"
    r"\b(?:severe|heavy|uncontrolled)\b.{0,30}\b(?:pain|bleeding)\b|"
    r"\b(?:pain|bleeding)\b.{0,30}\b(?:severe|heavy|uncontrolled)\b",
    re.IGNORECASE,
)

SOURCE_SITES = (
    "womenshealth.gov",
    "nhs.uk",
    "who.int",
    "medlineplus.gov",
    "cdc.gov",
    "acog.org",
)


def create_health_search(message):
    if EMERGENCY_TERMS.search(message):
        return {
            "reply": (
                "This may be an emergency. Call your local emergency number or go to "
                "an emergency department now. Do not rely on online search results "
                "for urgent symptoms."
            )
        }

    if not HEALTH_TERMS.search(message):
        return {
            "reply": (
                "I only help find Google Search results about women's and girls' "
                "health. Ask a health-related question to continue."
            )
        }

    site_filter = " OR ".join(f"site:{site}" for site in SOURCE_SITES)
    query = f"women's and girls' health {message} ({site_filter})"
    return {
        "reply": (
            "Here are Google Search results from selected health-information sources. "
            "These results are for general information, not diagnosis or treatment. "
            "Avoid putting names or other identifying details in your search."
        ),
        "search_url": "https://www.google.com/search?" + urlencode({"q": query}),
    }


@app.route("/")
def home():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/style.css")
def stylesheet():
    return send_from_directory(BASE_DIR, "style.css")


@app.route("/script.js")
def client_script():
    return send_from_directory(BASE_DIR, "script.js")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True)
    message = data.get("message") if isinstance(data, dict) else None
    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Please enter a health-related question."}), 400
    if len(message) > MAX_MESSAGE_LENGTH:
        return jsonify({"error": "Please keep your question under 500 characters."}), 400

    return jsonify(create_health_search(message.strip()))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
