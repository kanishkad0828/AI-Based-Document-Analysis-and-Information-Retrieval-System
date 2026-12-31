
from ai_engine.rag_engine import (
    generate_embeddings,
    build_vector_index,
    retrieve_chunks
)


# Sample document chunks

chunks = [

    "Lead-acid batteries are rechargeable batteries. "
    "Their advantages include low cost, reliability "
    "and high surge current capability.",

    "Lithium-ion batteries have high energy density "
    "and are commonly used in electric vehicles.",

    "Python is a programming language used in "
    "artificial intelligence and web development.",

    "A resume contains educational qualifications, "
    "technical skills and work experience.",

    "Flywheel energy storage systems store energy "
    "in the form of rotational kinetic energy."

]


# Generate embeddings

embeddings = generate_embeddings(chunks)


# Create FAISS index

index = build_vector_index(embeddings)


# Prepare RAG data

rag_data = {
    "chunks": chunks,
    "index": index,
    "chunk_count": len(chunks)
}


# User question

question = "What are the advantages of lead-acid batteries?"


# Retrieve relevant chunks

results = retrieve_chunks(question, rag_data)


# Display results

print("\nQuestion:", question)

print("\nTotal indexed chunks:", index.ntotal)

print("\nRetrieved chunks:\n")


for result in results:

    print("Chunk ID:", result["chunk_id"])

    print("Similarity score:", result["score"])

    print("Content:", result["text"])

    print("-" * 60)


# Verify the most relevant chunk

assert results[0]["chunk_id"] == 1

print("\nRetrieval test passed successfully!")
