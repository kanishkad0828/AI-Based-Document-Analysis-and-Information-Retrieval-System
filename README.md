# AI Document Intelligence Assistant


## Overview

AI Document Intelligence Assistant is an AI-powered document processing system that automatically analyzes documents and extracts meaningful information.

The system supports PDF and DOCX documents and provides:

- Document classification
- AI-based summarization
- Intelligent information extraction
- Question answering from uploaded documents


## Features

### 1. Document Upload

Users can upload:

- Resume
- Invoice
- Contract
- Reports


### 2. AI Document Classification

The system identifies document type using AI embeddings.


Example:

Input:
Resume document

Output:
Resume


### 3. AI Summarization

Generates a short summary from uploaded documents.


### 4. Intelligent Document Search

Users can ask questions:

Example:

"contact number"

Output:

Extracted contact information


## Technology Stack

Frontend:
- HTML
- CSS
- JavaScript


Backend:
- Python
- Flask


AI:
- Sentence Transformers
- NLP models


Document Processing:
- PyPDF
- python-docx


## Project Architecture


User Upload

↓

Document Extraction

↓

AI Processing Engine

↓

Classification + Summary + Information Extraction + QA Engine

↓

Dashboard Output



## How to Run


Install dependencies:
