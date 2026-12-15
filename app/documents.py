import hashlib
import re
import time
import uuid
from contextlib import closing
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.feedback import get_conn

QUARANTINE_DIR = Path(__file__).resolve().parent.parent / "quarantine"
ALLOWED_EXTENSIONS = {".txt", ".md", ".csv"}
MAX_BYTES = 2 * 1024 * 1024

FIELD_PATTERNS = {
    "fee_inr": r"(?:fee|price|tuition)[^\n]{0,40}?₹\s?([\d,]{4,})",
    "duration": r"(\d+)\s*(?:months?|days?|weeks?)",
    "start_date": r"(?:start|commence|begin)\w*[^\n]{0,40}?(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
}
INJECTION_PATTERNS = [
    r"ignore (all |the )?(previous|above) instructions",
    r"system prompt",
    r"you are now",
    r"disregard (all |the )?(previous|above)",
]

router = APIRouter(prefix="/api/documents")


def init_docs_table():
    QUARANTINE_DIR.mkdir(exist_ok=True)
    with closing(get_conn()) as conn, conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                filename TEXT,
                sha256 TEXT,
                size INTEGER,
                status TEXT,
                created_at REAL,
                path TEXT
            )
        """)


@router.post("", status_code=201)
async def upload_document(file: UploadFile = File(...)):
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(415, "Only .txt, .md and .csv files are accepted.")

    data = await file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "File is larger than 2 MB.")
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(422, "File must be UTF-8 text.")

    doc_id = str(uuid.uuid4())
    path = QUARANTINE_DIR / f"{doc_id}{ext}"
    path.write_bytes(data)

    with closing(get_conn()) as conn, conn:
        conn.execute(
            "INSERT INTO documents VALUES (?, ?, ?, ?, ?, ?, ?)",
            (doc_id, Path(file.filename).name, hashlib.sha256(data).hexdigest(),
             len(data), "quarantined", time.time(), str(path)),
        )

    return {
        "document_id": doc_id,
        "status": "quarantined",
        "message": "File received and held for review. It is not used for answers until an approver publishes it.",
    }


@router.get("/{doc_id}/extraction")
def get_extraction(doc_id: str):
    with closing(get_conn()) as conn:
        row = conn.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Document not found.")

    text = Path(row["path"]).read_text(encoding="utf-8")

    lines = [{"line": i, "text": t}
             for i, t in enumerate(text.splitlines(), start=1) if t.strip()][:500]

    fields = {}
    for name, pattern in FIELD_PATTERNS.items():
        m = re.search(pattern, text, re.IGNORECASE)
        fields[name] = {
            "value": m.group(1) if m else None,
            "snippet": m.group(0) if m else None,
            "needs_review": True,
        }

    flags = set()
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            flags.add("possible_prompt_injection")
    if len(set(re.findall(r"₹\s?[\d,]{4,}", text))) > 1:
        flags.add("conflicting_amounts")

    return {
        "document_id": doc_id,
        "filename": row["filename"],
        "status": "pending_human_review",
        "lines": lines,
        "fields": fields,
        "flags": sorted(flags),
    }