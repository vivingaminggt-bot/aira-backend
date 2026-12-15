from pathlib import Path
import csv, json

ROOT = Path(__file__).resolve().parents[1]
json_files = list(ROOT.rglob("*.json"))
for path in json_files:
    json.loads(path.read_text(encoding="utf-8"))
with (ROOT/"faq.csv").open(encoding="utf-8-sig",newline="") as f:
    faq=list(csv.DictReader(f))
assert len(faq)>=100
assert all(r["question"].strip() and r["answer"].strip() for r in faq)
sources=json.loads((ROOT/"knowledge/source_register.json").read_text(encoding="utf-8"))["sources"]
for r in faq:
    for sid in r["source_id"].split(";"):
        assert sid in sources, (r["question"],sid)
with (ROOT/"rag_documents/manifest.csv").open(encoding="utf-8-sig",newline="") as f:
    docs=list(csv.DictReader(f))
assert docs and all((ROOT/r["file_path"]).is_file() for r in docs)
print(f"Validated {len(json_files)} JSON files, {len(faq)} FAQs, {len(docs)} RAG documents.")
