import os
import time
import uuid
import tempfile
import logging
import threading

from dotenv import load_dotenv

from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    session,
    redirect,
    url_for,
    flash
)

from werkzeug.utils import secure_filename

from database.db import init_db

from auth import (
    auth,
    login_required,
    csrf_token,
    validate_csrf
)

from document_processor.docx_reader import extract_text_from_docx
from document_processor.pdf_reader import extract_text_from_pdf

from ai_engine.classifier import classify_document
from ai_engine.summarizer import summarize_document
from ai_engine.qa_engine import answer_question
from ai_engine.rag_engine import prepare_document


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

load_dotenv()

app = Flask(__name__)

logging.basicConfig(level=logging.INFO)


# Flask secret key

secret_key = os.getenv("FLASK_SECRET_KEY")

if not secret_key:
    raise RuntimeError(
        "FLASK_SECRET_KEY is missing from the .env file."
    )

app.config["SECRET_KEY"] = secret_key


# Session security

app.config.update(

    SESSION_COOKIE_HTTPONLY=True,

    SESSION_COOKIE_SAMESITE="Lax",

    SESSION_COOKIE_SECURE=False

)


# Initialize database

init_db()


# Register authentication routes

app.register_blueprint(auth)


# ==========================================
# TEMPLATE VARIABLES
# ==========================================

@app.context_processor
def inject_template_variables():

    return {

        "csrf_token": csrf_token(),

        "user_name": session.get("user_name", ""),

        "user_email": session.get("user_email", "")

    }


# ==========================================
# TEMPORARY DOCUMENT STORAGE
# ==========================================

ALLOWED_EXTENSIONS = {"pdf", "docx"}

documents = {}

documents_lock = threading.RLock()


# One-hour document inactivity timeout

SESSION_TIMEOUT = 3600


# ==========================================
# SESSION CLEANUP
# ==========================================

def remove_expired_documents():

    current_time = time.monotonic()

    with documents_lock:

        expired_ids = [

            document_id

            for document_id, data in documents.items()

            if not data["busy"]

            and current_time - data["last_access"]
            > SESSION_TIMEOUT

        ]

        for document_id in expired_ids:

            documents.pop(document_id, None)


def cleanup_user_documents(login_id):

    if not login_id:
        return

    with documents_lock:

        document_ids = [

            document_id

            for document_id, data in documents.items()

            if data.get("login_id") == login_id

        ]

        for document_id in document_ids:

            documents.pop(document_id, None)


# Connect logout cleanup to authentication

app.extensions["document_cleanup"] = cleanup_user_documents


# ==========================================
# DOCUMENT OWNERSHIP VALIDATION
# ==========================================

def get_owned_document(document_id):

    with documents_lock:

        document = documents.get(document_id)

        if not document:
            return None

        if document.get("user_id") != session.get("user_id"):
            return None

        if document.get("login_id") != session.get("login_id"):
            return None

        return document


# ==========================================
# FILE VALIDATION
# ==========================================

def allowed_file(filename):

    return (

        "." in filename

        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS

    )


# ==========================================
# REQUEST SECURITY
# ==========================================

@app.before_request
def cleanup_expired_sessions():

    remove_expired_documents()


@app.after_request
def add_security_headers(response):

    response.headers["Cache-Control"] = (

        "no-store, no-cache, must-revalidate, max-age=0"

    )

    response.headers["X-Content-Type-Options"] = "nosniff"

    response.headers["X-Frame-Options"] = "DENY"

    response.headers["Referrer-Policy"] = "no-referrer"

    return response


# ==========================================
# HOME / DOCUMENT UPLOAD PAGE
# ==========================================

@app.route("/")
@login_required
def home():

    current_document_id = None

    filename = None


    # Preserve the existing document session

    with documents_lock:

        for document_id, document in documents.items():

            if (

                document.get("user_id") == session.get("user_id")

                and document.get("login_id") == session.get("login_id")

            ):

                current_document_id = document_id

                filename = document["filename"]

                document["last_access"] = time.monotonic()

                break


    # Display the upload page without clearing history

    return render_template(

        "index.html",

        document_id=current_document_id,

        filename=filename

    )


# ==========================================
# DOCUMENT UPLOAD
# ==========================================

@app.route("/upload", methods=["POST"])
@login_required
def upload_file():

    validate_csrf()


    # Check whether a file was provided

    if "file" not in request.files:

        flash("No file selected.", "error")

        return redirect(url_for("home"))


    file = request.files["file"]


    if not file.filename:

        flash(

            "Please select a document.",

            "error"

        )

        return redirect(url_for("home"))


    # Validate document extension

    if not allowed_file(file.filename):

        flash(

            "Only PDF and DOCX files are supported.",

            "error"

        )

        return redirect(url_for("home"))


    filename = secure_filename(file.filename)


    if not filename or not allowed_file(filename):

        flash("Invalid filename.", "error")

        return redirect(url_for("home"))


    try:

        # Save the uploaded document temporarily

        with tempfile.TemporaryDirectory() as temp_dir:

            filepath = os.path.join(

                temp_dir,

                filename

            )

            file.save(filepath)


            # Extract document text

            if filename.lower().endswith(".pdf"):

                document_text = extract_text_from_pdf(

                    filepath

                )

            else:

                document_text = extract_text_from_docx(

                    filepath

                )


        # Temporary uploaded file is automatically removed


        # Validate extracted text

        if (

            not isinstance(document_text, str)

            or not document_text.strip()

        ):

            flash(

                "No readable text was found. "
                "Please upload a document containing selectable text.",

                "error"

            )

            return redirect(url_for("home"))


        # Document classification

        prediction = classify_document(document_text)


        # Document summarization

        summary = summarize_document(document_text)


        # Prepare document for RAG

        rag_data = prepare_document(document_text)


        # Generate unique document ID

        document_id = uuid.uuid4().hex


        # Store the new document session

        with documents_lock:

            # Remove previous documents only after
            # the new document has been processed

            cleanup_user_documents(

                session.get("login_id")

            )

            documents[document_id] = {

                "user_id": session["user_id"],

                "login_id": session["login_id"],

                "filename": filename,

                "document_text": document_text,

                "rag_data": rag_data,

                "category": prediction["category"],

                "confidence": prediction["confidence"],

                "summary": summary,

                "history": [],

                "busy": False,

                "last_access": time.monotonic()

            }


        # Redirect to the document overview page

        return redirect(

            url_for(

                "dashboard",

                document_id=document_id

            ),

            code=303

        )


    except Exception as error:

        app.logger.error(

            "Document processing failed: %s",

            type(error).__name__

        )

        flash(

            "Unable to process the document. "
            "Please check the file and try again.",

            "error"

        )

        return redirect(url_for("home"))


# ==========================================
# SHARED DOCUMENT PAGE HANDLER
# ==========================================

def render_document_page(document_id, template_name):

    with documents_lock:

        # Verify document ownership

        document = get_owned_document(document_id)

        if document is None:

            flash(

                "Your document session is unavailable "
                "or has expired. Please upload a document.",

                "warning"

            )

            return redirect(url_for("home"))


        # Update document activity

        document["last_access"] = time.monotonic()


        # Prepare document information

        template_data = {

            "document_id": document_id,

            "filename": document["filename"],

            "category": document["category"],

            "confidence": document["confidence"],

            "summary": document["summary"],

            "document_text": document["document_text"],

            "history": [

                item.copy()

                for item in document["history"]

            ],

            "answer": ""

        }


    # Display the requested HTML page

    return render_template(

        template_name,

        **template_data

    )


# ==========================================
# DOCUMENT OVERVIEW PAGE
# ==========================================

@app.route("/dashboard/<document_id>")
@login_required
def dashboard(document_id):

    return render_document_page(

        document_id,

        "dashboard.html"

    )


# ==========================================
# DOCUMENT SUMMARY PAGE
# ==========================================

@app.route("/dashboard/<document_id>/summary")
@login_required
def document_summary(document_id):

    return render_document_page(

        document_id,

        "summary.html"

    )


# ==========================================
# DOCUMENT CHAT PAGE
# ==========================================

@app.route("/dashboard/<document_id>/chat")
@login_required
def document_chat(document_id):

    return render_document_page(

        document_id,

        "chat.html"

    )


# ==========================================
# EXTRACTED TEXT PAGE
# ==========================================

@app.route("/dashboard/<document_id>/extracted-text")
@login_required
def document_extracted_text(document_id):

    return render_document_page(

        document_id,

        "extracted_text.html"

    )


# ==========================================
# AI QUESTION ANSWERING
# ==========================================

@app.route("/ask", methods=["POST"])
@login_required
def ask():

    validate_csrf()


    # Receive JSON request

    data = request.get_json(silent=True)


    if not isinstance(data, dict):

        return jsonify({

            "error": "Invalid request."

        }), 400


    document_id = data.get("document_id")

    question = data.get("question", "")


    # Validate document ID

    if not isinstance(document_id, str):

        return jsonify({

            "error": "Invalid document ID."

        }), 400


    # Validate question

    if (

        not isinstance(question, str)

        or not question.strip()

    ):

        return jsonify({

            "error": "Please enter a valid question."

        }), 400


    question = question.strip()


    if len(question) > 2000:

        return jsonify({

            "error": "Please enter a shorter question."

        }), 400


    # Verify document ownership and availability

    with documents_lock:

        document = get_owned_document(document_id)


        if document is None:

            return jsonify({

                "error": (

                    "Document session expired or unavailable. "

                    "Please upload your document again."

                )

            }), 404


        # Prevent simultaneous AI requests

        if document["busy"]:

            return jsonify({

                "error": (

                    "Another question is being processed. "

                    "Please wait and try again."

                )

            }), 409


        document["busy"] = True

        document["last_access"] = time.monotonic()


        # Prepare document and conversation context

        rag_data = document["rag_data"]

        conversation_history = [

            item.copy()

            for item in document["history"]

        ]


    try:

        # Generate context-aware AI response using RAG

        answer = answer_question(

            rag_data,

            question,

            conversation_history

        )


        # Validate AI response

        if (

            not isinstance(answer, str)

            or not answer.strip()

        ):

            raise ValueError(

                "Empty or invalid AI response."

            )


        answer = answer.strip()


        with documents_lock:

            # Ensure the document was not removed
            # while the AI was generating an answer

            if documents.get(document_id) is not document:

                return jsonify({

                    "error": (

                        "The document session is no longer available."

                    )

                }), 404


            # Retain question and answer

            document["history"].append({

                "question": question,

                "answer": answer

            })


            document["last_access"] = time.monotonic()


            updated_history = [

                item.copy()

                for item in document["history"]

            ]


        # Return complete conversation history

        return jsonify({

            "success": True,

            "question": question,

            "answer": answer,

            "history": updated_history

        })


    except Exception as error:

        app.logger.error(

            "Question answering failed: %s",

            type(error).__name__

        )

        return jsonify({

            "error": (

                "Unable to generate an answer. "

                "Please try again."

            )

        }), 500


    finally:

        with documents_lock:

            document["busy"] = False

            document["last_access"] = time.monotonic()


# ==========================================
# CLEAR CONVERSATION HISTORY
# ==========================================

@app.route("/clear-history", methods=["POST"])
@login_required
def clear_history():

    validate_csrf()


    data = request.get_json(silent=True)


    if not isinstance(data, dict):

        return jsonify({

            "error": "Invalid request."

        }), 400


    document_id = data.get("document_id")


    if not isinstance(document_id, str):

        return jsonify({

            "error": "Invalid document ID."

        }), 400


    with documents_lock:

        document = get_owned_document(document_id)


        if document is None:

            return jsonify({

                "error": "Document session not found."

            }), 404


        if document["busy"]:

            return jsonify({

                "error": (

                    "Please wait until the AI finishes responding."

                )

            }), 409


        # Clear only conversation history

        document["history"].clear()

        document["last_access"] = time.monotonic()


    return jsonify({

        "success": True,

        "message": "Conversation history cleared."

    })


# ==========================================
# RUN FLASK APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=False

    )