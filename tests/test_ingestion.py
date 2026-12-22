from app.services.embeddings import generate_embeddings
from app.services.pdf_loader import extract_text
from app.services.text_splitter import clean_text, split_text


def test_ingestion():
    text = extract_text("data/sample.pdf")

    cleaned_text = clean_text(text)

    chunks = split_text(cleaned_text)

    embeddings = generate_embeddings(chunks)

    assert len(chunks) > 0
    assert len(embeddings) == len(chunks)
    assert all(len(vector) == 384 for vector in embeddings)

    print("Number of chunks:", len(chunks))
    print("Number of embeddings:", len(embeddings))
    print("Vector dimensions:", len(embeddings[0]))
    print("Document processing successful!")


if __name__ == "__main__":
    test_ingestion()