from transformers import pipeline


# Load AI summarization model
summarizer = pipeline(
    "text-generation",
    model="google/flan-t5-base"
)


def summarize_document(text):

    text = text[:2000]

    prompt = f"""
    Summarize this document in simple points:

    {text}
    """

    result = summarizer(
        prompt,
        max_length=150,
        do_sample=False
    )

    return result[0]["generated_text"]