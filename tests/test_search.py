from app.services.embeddings import generate_embeddings
from app.services.vector_store import search_embeddings, client

try:
    question = input("Enter your question: ")

    query_embedding = generate_embeddings([question])[0]

    results = search_embeddings(query_embedding)

    for result in results:
        print("\nSimilarity Score:", result.score)
        print("Text:", result.payload["text"])
        print("Tenant ID:", result.payload["tenant_id"])
        print("Document ID:", result.payload["document_id"])

finally:
    client.close()