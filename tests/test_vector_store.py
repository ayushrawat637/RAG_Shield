from app.services.pdf_loader import extract_text
from app.services.text_splitter import clean_text, split_text
from app.services.embeddings import generate_embeddings
from app.services.vector_store import (
    create_collection,
    store_embeddings,
    client
)

try:
    create_collection()

    text = extract_text("data/sample.pdf")

    cleaned_text = clean_text(text)

    chunks = split_text(cleaned_text)

    embeddings = generate_embeddings(chunks)

    store_embeddings(
        chunks,
        embeddings,
        tenant_id="company_1",
        document_id="doc_1"
    )
finally:
    client.close()