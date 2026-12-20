from app.services.vector_store import (
    update_document_roles,
    client
)

try:
    update_document_roles(
        "company_1",
        "doc_1",
        ["admin", "hr", "employee"]
    )

    update_document_roles(
        "company_1",
        "leave_policy_1",
        ["admin", "hr", "employee"]
    )

    update_document_roles(
        "company_2",
        "leave_policy_2",
        ["admin", "hr", "employee"]
    )

    print("All existing document permissions updated!")

finally:
    client.close()