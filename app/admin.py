import time
import uuid
from contextlib import closing

from fastapi import APIRouter, Depends, HTTPException

from app.feedback import get_conn
from app.security import require_role

router = APIRouter(prefix="/api/admin")


def init_admin_tables():
    with closing(get_conn()) as conn, conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS admin_audit (
                id TEXT PRIMARY KEY,
                role TEXT,
                action TEXT,
                target TEXT,
                created_at REAL
            )
        """)


def change_document_status(doc_id, role, allowed_from, new_status, action):
    with closing(get_conn()) as conn, conn:
        row = conn.execute("SELECT status FROM documents WHERE id = ?", (doc_id,)).fetchone()
        if row is None:
            raise HTTPException(404, "Document not found.")
        if row["status"] not in allowed_from:
            raise HTTPException(409, f"Cannot {action} a document that is '{row['status']}'.")
        conn.execute("UPDATE documents SET status = ? WHERE id = ?", (new_status, doc_id))
        conn.execute(
            "INSERT INTO admin_audit VALUES (?, ?, ?, ?, ?)",
            (str(uuid.uuid4()), role, action, doc_id, time.time()),
        )
    return {"document_id": doc_id, "status": new_status}


@router.get("/documents")
def list_documents(role: str = Depends(require_role("viewer"))):
    with closing(get_conn()) as conn:
        rows = conn.execute(
            "SELECT id, filename, status, size, sha256, created_at FROM documents ORDER BY created_at DESC"
        ).fetchall()
    return [dict(r) for r in rows]


@router.post("/documents/{doc_id}/approve")
def approve_document(doc_id: str, role: str = Depends(require_role("approver"))):
    return change_document_status(doc_id, role, ["quarantined"], "approved", "approve")


@router.post("/documents/{doc_id}/publish")
def publish_document(doc_id: str, role: str = Depends(require_role("approver"))):
    return change_document_status(doc_id, role, ["approved"], "published", "publish")


@router.post("/documents/{doc_id}/reject")
def reject_document(doc_id: str, role: str = Depends(require_role("approver"))):
    return change_document_status(doc_id, role, ["quarantined", "approved"], "rejected", "reject")


@router.get("/audit")
def audit_log(role: str = Depends(require_role("viewer"))):
    with closing(get_conn()) as conn:
        rows = conn.execute(
            "SELECT role, action, target, created_at FROM admin_audit ORDER BY created_at DESC LIMIT 100"
        ).fetchall()
    return [dict(r) for r in rows]