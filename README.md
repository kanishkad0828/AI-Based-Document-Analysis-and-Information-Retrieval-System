
# DocIntel AI – AI-Based Document Analysis and Information Retrieval System

## Overview

DocIntel AI is an intelligent document processing and information retrieval application powered by Large Language Models (LLMs) and Retrieval-Augmented Generation (RAG).

The application enables users to upload PDF and DOCX documents, automatically classify documents, generate meaningful summaries, and interact with their content through a context-aware AI chatbot.

The system combines Google Gemini, semantic embeddings, FAISS vector search, and prompt engineering to generate relevant, document-grounded responses.

---

## Problem Statement

Extracting relevant information from lengthy documents manually can be time-consuming and inefficient.

DocIntel AI addresses this problem by automating document analysis and enabling users to retrieve relevant information through natural language conversations.

---

## Key Features

### 1. User Authentication

- User registration and login
- Password hashing using Werkzeug
- SQLite-based user management
- Session-based authentication
- CSRF protection
- User-specific document sessions

### 2. Intelligent Document Processing

- Supports PDF and DOCX documents
- Automatic text extraction
- File format validation
- Temporary document processing
- Extracted text viewing and copying

### 3. AI-Powered Document Classification

- Gemini-based document classification
- Supports multiple document categories
- AI-estimated classification certainty
- Handles unknown document categories

### 4. Automatic Document Summarization

- Generates concise document overviews
- Identifies important information
- Extracts key points and conclusions
- Reduces manual document reading effort

### 5. Retrieval-Augmented Generation (RAG)

- Document text chunking
- Overlapping text chunks
- Semantic embedding generation
- FAISS vector indexing
- Similarity-based information retrieval
- Top-K relevant context retrieval
- Document-grounded response generation

### 6. Context-Aware AI Chatbot

- Natural language question answering
- Contextual follow-up questions
- Conversation history
- Standalone question rewriting
- Document-based response generation
- Insufficient-information handling
- Clear conversation and copy response functionality

### 7. Prompt Engineering

- Persona-based prompting
- Structured instructions
- Context-aware prompting
- Question rewriting
- Document-grounding instructions
- Hallucination mitigation
- Instructions to resist document-based prompt injection

### 8. Interactive Web Interface

- Professional multi-page dashboard
- Sidebar navigation
- Document overview
- Dedicated summary page
- Dedicated AI chatbot page
- Extracted text page
- Document processing animations
- Responsive interface
- Session-based conversation history

---

## System Architecture

![DocIntel AI System Architecture](docs/architecture.png)

The application integrates frontend interaction, authentication, backend processing, document analysis, semantic retrieval, and LLM-based response generation.

---

## RAG Workflow

### Stage 1: Document Preparation

1. Upload a PDF or DOCX document.
2. Extract text using document processing libraries.
3. Split the extracted text into overlapping chunks.
4. Convert each chunk into a numerical embedding.
5. Store the embeddings in an in-memory FAISS vector index.

### Stage 2: Information Retrieval and Answer Generation

1. Receive the user's question.
2. Rewrite contextual follow-up questions using conversation history.
3. Generate an embedding for the search question.
4. Perform similarity search using FAISS.
5. Retrieve the most relevant document chunks.
6. Construct a document-grounded prompt.
7. Generate an answer using Google Gemini.
8. Display the response and update conversation history.

### RAG Configuration

| Parameter | Configuration |
|---|---|
| Embedding Model | all-MiniLM-L6-v2 |
| Embedding Dimensions | 384 |
| Chunk Size | 1000 characters |
| Chunk Overlap | 200 characters |
| Vector Index | FAISS IndexFlatIP |
| Similarity Method | Cosine similarity using normalized embeddings |
| Top-K Retrieval | 3 chunks |
| Conversation Context | Last 5 conversation exchanges |
| Vector Storage | In-memory |

---

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | HTML, CSS, JavaScript |
| Backend Framework | Flask |
| Large Language Model | Google Gemini |
| LLM SDK | google-genai |
| Embedding Model | Sentence Transformers |
| Semantic Embeddings | all-MiniLM-L6-v2 |
| Vector Search | FAISS |
| Numerical Operations | NumPy |
| PDF Processing | pypdf |
| DOCX Processing | python-docx |
| User Database | SQLite |
| Authentication | Flask Sessions, Werkzeug |
| Environment Configuration | python-dotenv |
| Version Control | Git and GitHub |

---

## Project Structure

```text
AI-Document-Intelligence-Assistant/
│
├── ai_engine/
│   ├── __init__.py
│   ├── classifier.py
│   ├── summarizer.py
│   ├── qa_engine.py
│   ├── llm_service.py
│   └── rag_engine.py
│
├── database/
│   ├── __init__.py
│   └── db.py
│
├── document_processor/
│   ├── __init__.py
│   ├── pdf_reader.py
│   └── docx_reader.py
│
├── static/
│   ├── style.css
│   ├── auth.css
│   └── script.js
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── dashboard.html
│   ├── summary.html
│   ├── chat.html
│   ├── extracted_text.html
│   ├── login.html
│   └── register.html
│
├── docs/
│   └── architecture.png
│
├── screenshots/
├── demo/
│
├── app.py
├── auth.py
├── test_classifier.py
├── test_rag.py
├── requirements.txt
├── .gitignore
└── README.md
```

Private configuration files, user databases, uploaded documents, virtual environments, and temporary files are excluded from version control.

---

## Installation and Setup

### Prerequisites

- Python 3.13 (development environment)
- Git
- Internet connection
- Google Gemini API key

### Step 1: Clone the Repository

Copy the repository URL from GitHub and execute:

```bash
git clone <repository-url>
cd AI-Document-Intelligence-Assistant
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the root directory.

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
FLASK_SECRET_KEY=your_generated_secret_key
```

Obtain a Gemini API key from Google AI Studio:

https://aistudio.google.com/

Generate a random Flask secret key using:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the generated value into the `FLASK_SECRET_KEY` environment variable.

Never commit the `.env` file or expose private API keys.

The configured Gemini model must be available to the API account being used.

### Step 5: Run the Application

```bash
python app.py
```

Open the following address in a web browser:

```text
http://127.0.0.1:5000
```

The SQLite user database is initialized by the application. The embedding model may be downloaded during its first use.

---

## How to Use

1. Register a new user account.
2. Sign in to the application.
3. Upload a PDF or DOCX document.
4. Click Analyze Document.
5. View the document classification and overview.
6. Navigate to the Document Summary page.
7. Open Document Chat and ask questions.
8. Continue with contextual follow-up questions.
9. View or copy the extracted document text.
10. Clear the conversation or log out when finished.

---

## Application Use Cases

| Domain | Application |
|---|---|
| Human Resources | Resume analysis and information retrieval |
| Education | Understanding academic documents and study materials |
| Research | Summarizing research papers and retrieving relevant information |
| Finance | Extracting information from invoices and financial documents |
| Legal | Reviewing contracts and locating relevant clauses |
| Enterprise | Searching internal reports and business documents |
| Digital Libraries | Retrieving information from digital documents |

---

## Testing and Evaluation

The application has undergone basic functional testing covering:

- User registration and login
- PDF document processing
- Document classification
- AI-generated summarization
- Semantic information retrieval
- Contextual follow-up questions
- Unsupported question handling
- Multi-page navigation
- Conversation history retention
- Clear history functionality
- Logout and session reset

The project also includes a RAG retrieval test script.

```bash
python test_rag.py
```

Dependency compatibility can be checked using:

```bash
python -m pip check
```

Testing focuses on functional correctness. Formal accuracy benchmarks, large-scale performance evaluation, and production security testing remain future work.

---

## Screenshots

### 1. User Login
![Login Page](screenshots/login.png)

### 2. User Registration
![Registration Page](screenshots/registration.png)

### 3. Document Upload
![Document Upload](screenshots/upload.png)

### 4. Document Overview
![Document Overview](screenshots/document%20overview.png)

### 5. Document Summary
![Document Summary](screenshots/document%20summary.png)

### 6. Document Chat
![Document Chat](screenshots/document%20chat.png)

### 7. Extracted Text
![Extracted Text](screenshots/extracted%20text.png)

---


---

## Project Demo

Watch the demonstration of DocIntel AI, showcasing document analysis, AI summarization, RAG-based question answering, conversation history, and user authentication.

[Watch Project Demo](demo/demo.mp4)

---

## Security and Privacy

- Passwords are stored as hashes rather than plain text.
- API keys are managed using environment variables.
- Document access is restricted to the associated authenticated session.
- Document data and conversation history are maintained temporarily in memory.
- Logout clears the associated document session.
- Inactive document sessions are subject to expiration.
- Uploaded document content may be transmitted to the Gemini API for analysis and response generation.

This application is a development prototype and is not intended for production deployment without additional security controls.

---

## Current Limitations

- Scanned PDFs without extractable text require OCR support.
- Retrieval quality depends on document content, chunking, and embedding relevance.
- AI-generated responses may contain inaccuracies.
- Top-K retrieval may miss information outside the retrieved sections.
- Gemini API availability and usage limits affect application functionality.
- Document sessions are stored in memory and are not permanently retained.
- Closing the browser does not guarantee immediate server-side session deletion.

---

## Future Enhancements

- OCR support for scanned documents
- Page-level source citations
- Hybrid keyword and semantic search
- Advanced retrieval reranking
- Multi-document question answering
- Streaming AI responses
- Multilingual document processing
- Formal RAG evaluation and benchmarking
- Cloud deployment
- Production-grade security and resource management

---

## Author

**Kanishka D**

Developed as an AI engineering and intelligent document processing project, integrating Large Language Models, Retrieval-Augmented Generation, semantic search, prompt engineering, and full-stack web development.
