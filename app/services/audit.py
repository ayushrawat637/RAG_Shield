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

def get_audit_logs(tenant_id, limit=50):
    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT *
            FROM audit_logs
            WHERE tenant_id = ?
            ORDER BY id DESC
            LIMIT ?
        """, (tenant_id, limit)).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()