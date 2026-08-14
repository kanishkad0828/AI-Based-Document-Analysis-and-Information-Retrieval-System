from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


# Load AI model
model = SentenceTransformer("all-MiniLM-L6-v2")


# Document category examples
document_examples = {

    "Resume": """
    education skills experience projects
    programming languages certifications
    """,

    "Invoice": """
    invoice number vendor amount payment
    total cost billing transaction
    """,

    "Contract": """
    agreement terms conditions legal
    parties signature duration
    """,

    "Report": """
    analysis results statistics
    performance revenue findings
    """
}


def classify_document(text):

    categories = list(document_examples.keys())

    examples = list(document_examples.values())


    # Convert uploaded document into AI vector
    text_embedding = model.encode([text])


    # Convert category examples into vectors
    category_embeddings = model.encode(examples)


    # Compare similarity
    similarity = cosine_similarity(
        text_embedding,
        category_embeddings
    )


    # Find highest matching category
    best_match = similarity.argmax()


    confidence = similarity[0][best_match]


    return {
        "category": categories[best_match],
        "confidence": round(float(confidence) * 100, 2)
    }