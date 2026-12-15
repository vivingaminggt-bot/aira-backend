import csv
import json
from dataclasses import dataclass
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "seed_data"


@dataclass
class Record:
    record_type: str      # "faq", "course", or "rag"
    record_id: str
    title: str
    text: str
    source_id: str
    evidence_status: str


def _read_json(name):
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def _read_csv(name):
    with (DATA_DIR / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_knowledge():
    records = []

    for i, row in enumerate(_read_csv("faq.csv"), start=1):
        records.append(Record(
            record_type="faq",
            record_id=f"FAQ-{i:03d}",
            title=row["question"],
            text=row["answer"],
            source_id=row["source_id"],
            evidence_status=row["answer_status"],
        ))

    for course in _read_json("courses.json")["courses"]:
        dur = course["duration"]
        fee = course["fee_inr"]
        text = (
            f"{course['description']} "
            f"Duration: {dur.get('value')} {dur.get('unit') or ''} ({dur.get('status')}). "
            f"Fee: INR {fee.get('amount')} ({fee.get('status')})."
        )
        records.append(Record(
            record_type="course",
            record_id=course["name"],
            title=course["name"],
            text=text,
            source_id="SRC-OFFICIAL-COURSES",
            evidence_status=course["status"],
        ))

    for row in _read_csv("rag_documents/manifest.csv"):
        body = (DATA_DIR / row["file_path"]).read_text(encoding="utf-8")
        records.append(Record(
            record_type="rag",
            record_id=row["document_id"],
            title=row["title"],
            text=body,
            source_id=row["source_ids"],
            evidence_status=row["evidence_status"],
        ))

    return records