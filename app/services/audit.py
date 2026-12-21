from datetime import datetime, timezone
from app.services.database import get_connection


def log_event(
    username,
    tenant_id,
    role,
    action,
    status,
    details=None
):
    connection = get_connection()

    try:
        timestamp = datetime.now(timezone.utc).isoformat()

        connection.execute("""
            INSERT INTO audit_logs (
                username,
                tenant_id,
                role,
                action,
                status,
                details,
                timestamp
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            username,
            tenant_id,
            role,
            action,
            status,
            details,
            timestamp
        ))

        connection.commit()

    finally:
        connection.close()
        