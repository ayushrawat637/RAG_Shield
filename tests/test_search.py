from app.services.embeddings import generate_embeddings
from app.services.vector_store import client, search_embeddings

try:
    question = input("Enter your question: ")
    tenant_id = input("Enter tenant ID: ")
    role = input("Enter your role: ")

    query_embedding = generate_embeddings([question])[0]

    results = search_embeddings(query_embedding, tenant_id, role)

    for result in results:
        print("\nText:", result.payload["text"])
        print("Score:", result.score)
        print("Tenant ID:", result.payload["tenant_id"])
        print("Document ID:", result.payload["document_id"])
        print("Allowed roles:", result.payload["allowed_roles"])

    if not results:
        print("No relevant documents found.")

finally:
    client.close()