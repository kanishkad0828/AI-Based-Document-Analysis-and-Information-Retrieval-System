
import faiss
import numpy as np

from functools import lru_cache
from sentence_transformers import SentenceTransformer


# RAG configuration

MODEL_NAME = "all-MiniLM-L6-v2"

CHUNK_SIZE = 1000

CHUNK_OVERLAP = 200

TOP_K = 3


# Load the embedding model only when required

@lru_cache(maxsize=1)
def get_embedding_model():

    return SentenceTransformer(MODEL_NAME)


# Step 1: Divide document into chunks

def chunk_text(
    text,
    chunk_size=CHUNK_SIZE,
    overlap=CHUNK_OVERLAP
):

    if not isinstance(text, str) or not text.strip():
        return []

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid chunk overlap.")

    chunks = []

    start = 0

    while start < len(text):

        end = min(start + chunk_size, len(text))

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end == len(text):
            break

        start = end - overlap

    return chunks


# Step 2: Generate embeddings

def generate_embeddings(chunks):

    if not chunks:
        raise ValueError("No document chunks available.")

    model = get_embedding_model()

    embeddings = model.encode(
        chunks,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    return np.ascontiguousarray(
        embeddings,
        dtype=np.float32
    )


# Step 3: Create FAISS vector index

def build_vector_index(embeddings):

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    return index


# Step 4: Prepare document for RAG

def prepare_document(text):

    chunks = chunk_text(text)

    if not chunks:
        raise ValueError("Document contains no valid text.")

    embeddings = generate_embeddings(chunks)

    index = build_vector_index(embeddings)

    return {
        "chunks": chunks,
        "index": index,
        "chunk_count": len(chunks)
    }


# Step 5: Retrieve relevant document chunks

def retrieve_chunks(
    question,
    rag_data,
    top_k=TOP_K
):

    if not isinstance(question, str) or not question.strip():
        return []

    if top_k <= 0:
        raise ValueError("Top-K must be positive.")

    chunks = rag_data["chunks"]

    index = rag_data["index"]

    if not chunks:
        return []

    model = get_embedding_model()

    question_embedding = model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    question_embedding = np.ascontiguousarray(
        question_embedding,
        dtype=np.float32
    )

    k = min(top_k, len(chunks))

    scores, indices = index.search(
        question_embedding,
        k
    )

    results = []

    for score, chunk_index in zip(
        scores[0],
        indices[0]
    ):

        if 0 <= chunk_index < len(chunks):

            results.append({
                "chunk_id": int(chunk_index) + 1,
                "text": chunks[chunk_index],
                "score": round(float(score), 4)
            })

    return results
