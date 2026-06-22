from flask import Flask, render_template, request
from ml_summarizer import ml_summary, detect_language
from gtts import gTTS
from docx import Document
import os
import re

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
STATIC_FOLDER = "static"
AUDIO_FILE = os.path.join(STATIC_FOLDER, "summary.mp3")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(STATIC_FOLDER, exist_ok=True)

def clean_text(text):
    return re.sub(r"\s+", " ", text).strip()

def speak_text(text, lang="en"):
    tts = gTTS(text=text, lang=lang)
    tts.save(AUDIO_FILE)

def read_txt(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def read_docx(path):
    doc = Document(path)
    return "\n".join(p.text for p in doc.paragraphs)

# ---------- SPLASH 1 ----------
@app.route("/")
def splash1():
    return render_template("splash1.html")

# ---------- SPLASH 2 ----------
@app.route("/splash2/")
def splash2():
    return render_template("splash2.html")

# ---------- OPTION 1 : index.html ----------
@app.route("/index/", methods=["GET", "POST"])
def index():
    text = summary = ""
    length = "medium"
    audio_ready = False

    if request.method == "POST":
        text = request.form.get("text", "")
        length = request.form.get("length", "medium")
        ratio = {"short":0.15, "medium":0.3, "long":0.5}[length]

        if text.strip():
            summary = clean_text(ml_summary(text, ratio))
            lang = detect_language(summary)
            speak_text(summary, lang)
            audio_ready = True

    return render_template(
        "index.html",
        text=text,
        summary=summary,
        length=length,
        audio_ready=audio_ready
    )

# ---------- OPTION 2 : upload.html ----------
@app.route("/upload/", methods=["GET", "POST"])
def upload():
    text = summary = ""
    length = "medium"
    audio_ready = False

    if request.method == "POST":
        file = request.files.get("file")
        length = request.form.get("length", "medium")

        if file:
            path = os.path.join(UPLOAD_FOLDER, file.filename)
            file.save(path)

            if file.filename.endswith(".txt"):
                text = read_txt(path)
            elif file.filename.endswith(".docx"):
                text = read_docx(path)

            ratio = {"short":0.15, "medium":0.3, "long":0.5}[length]

            if text.strip():
                summary = clean_text(ml_summary(text, ratio))
                lang = detect_language(summary)
                speak_text(summary, lang)
                audio_ready = True

    return render_template(
        "upload.html",
        text=text,
        summary=summary,
        length=length,
        audio_ready=audio_ready
    )

# ---------- OPTION 3 : index2.html ----------
@app.route("/index2/")
def index2():
    return render_template("index2.html")

if __name__ == "__main__":
    app.run(debug=True)
