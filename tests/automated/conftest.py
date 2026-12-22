
import importlib
from unittest.mock import patch

import pytest
from qdrant_client import QdrantClient


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    from app.services import database

    monkeypatch.setattr(
        database,
        "DATABASE_PATH",
        str(tmp_path / "test_ragshield.db")
    )

    database.create_tables()

    return database


@pytest.fixture
def test_vector_store(monkeypatch):
    test_client = QdrantClient(":memory:")

    try:
        with patch(
            "qdrant_client.QdrantClient",
            return_value=test_client
        ):
            vector_store = importlib.import_module(
                "app.services.vector_store"
            )

        monkeypatch.setattr(
            vector_store,
            "client",
            test_client
        )

        vector_store.create_collection()

        yield vector_store

    finally:
        test_client.close()


@pytest.fixture
def registered_user(test_db):
    test_db.create_tenant(
        "test_company",
        "Test Company"
    )

    test_db.create_user(
        "test_admin",
        "TestPassword123!",
        "test_company",
        "admin"
    )

    return test_db


@pytest.fixture
def tenant_documents(test_vector_store):
    from app.config import EMBEDDING_DIMENSION

    vector = [1.0] + [0.0] * (EMBEDDING_DIMENSION - 1)

    documents = [
        ("company_1", "confidential", ["admin"]),
        ("company_1", "hr_policy", ["admin", "hr"]),
        ("company_1", "leave_policy", ["admin", "hr", "employee"]),
        ("company_2", "confidential", ["admin"]),
    ]

    for tenant, document, roles in documents:
        test_vector_store.store_embeddings(
            chunks=[f"{tenant} {document} information"],
            embeddings=[vector],
            tenant_id=tenant,
            document_id=document,
            allowed_roles=roles
        )

    return test_vector_store, vector


@pytest.fixture
def api_client(test_db, tenant_documents, monkeypatch):
    from fastapi.testclient import TestClient

    from app.services import rate_limiter

    store, vector = tenant_documents

    test_db.create_tenant("company_1", "Company 1")
    test_db.create_tenant("company_2", "Company 2")

    users = [
        ("admin1", "company_1", "admin"),
        ("employee1", "company_1", "employee"),
        ("admin2", "company_2", "admin"),
    ]

    for username, tenant, role in users:
        test_db.create_user(
            username,
            "TestPassword123!",
            tenant,
            role
        )

    with (
        patch("app.services.embeddings.generate_embeddings",
              return_value=[vector]),
        patch("app.services.llm.generate_answer",
              return_value="Test answer")
    ):
        main = importlib.import_module("app.main")

    monkeypatch.setattr(
        main,
        "generate_embeddings",
        lambda texts: [vector]
    )

    monkeypatch.setattr(
        main,
        "generate_answer",
        lambda prompt: "Test answer"
    )

    monkeypatch.setattr(
        main,
        "search_embeddings",
        store.search_embeddings
    )

    monkeypatch.setattr(
        rate_limiter,
        "request_history",
        {}
    )

    with TestClient(main.app) as client:
        yield client
