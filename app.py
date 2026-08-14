from document_processor.docx_reader import extract_text_from_docx
from document_processor.pdf_reader import extract_text_from_pdf

from flask import Flask, render_template, request

from ai_engine.classifier import classify_document
from ai_engine.summarizer import summarize_document
from ai_engine.qa_engine import answer_question

import os


app = Flask(__name__)

document_text = ""


UPLOAD_FOLDER = "uploads"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER



@app.route("/")
def home():
    return render_template("index.html")



@app.route("/upload", methods=["POST"])
def upload_file():

    global document_text


    if "file" not in request.files:
        return "No file selected"


    file = request.files["file"]


    if file.filename == "":
        return "No file selected"



    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        file.filename
    )


    file.save(filepath)



    # Extract text

    if file.filename.lower().endswith(".pdf"):

        document_text = extract_text_from_pdf(filepath)


    elif file.filename.lower().endswith(".docx"):

        document_text = extract_text_from_docx(filepath)


    else:

        return "Only PDF and DOCX files are supported"



    # Classification

    prediction = classify_document(document_text)



    # Summary

    summary = summarize_document(document_text)



    return render_template(
        "dashboard.html",
        category=prediction["category"],
        confidence=prediction["confidence"],
        summary=summary,
        answer=""
    )





@app.route("/ask", methods=["POST"])
def ask():


    question = request.form["question"]


    answer = answer_question(
        document_text,
        question
    )


    return render_template(
        "dashboard.html",
        category="",
        confidence="",
        summary="",
        answer=answer
    )





if __name__ == "__main__":

    app.run(debug=True)