# AIRA AI Assistant — Internship Project Specification

## 1. Purpose

Build an AI-powered company assistant for AIRA Global Tech that answers questions about the company and programs, retrieves grounded answers from approved knowledge, remembers only useful session context, supports recommendations, processes uploaded documents for review, and provides knowledge administration and analytics. It is an informational assistant, not an admissions decision-maker, legal authority, placement guarantor, or substitute for an official agreement.

## 2. Required behavior

1. Answer with concise, source-grounded responses and show a source/evidence label to the UI.
2. Say when an answer is missing, stale, conflicting, or user-supplied/unverified. Do not invent prices, course terms, policies, placement outcomes, credentials, legal identity, or contact details.
3. Separate course listing price from a binding quote. Preserve the special flagship fee and standard tuition as separate records.
4. Do not treat synthetic document fixtures, user chat, or unapproved uploads as trusted company knowledge.
5. Make recommendations based on explicit user goals/preferences and explain why; never promise outcomes or infer eligibility.
6. Support session reset, feedback, correction submission, and human review.

## 3. Suggested stack

- Frontend: React + TypeScript; accessible chat, citations/evidence badges, feedback controls, upload/review flow, admin pages.
- API: Python 3.11+ and FastAPI; Pydantic request/response models, async calls, authentication for admin routes.
- Database: PostgreSQL for approved knowledge metadata, users/admins, document versions, feedback and analytics. Avoid storing raw personal chat unless needed and consented.
- Retrieval: ChromaDB or FAISS for prototypes; choose a production vector service only after privacy, backup and access needs are decided. Keep canonical records in PostgreSQL/files, not only in the vector store.
- Embeddings: provider/model configurable. Gemini or OpenAI API can supply LLM and embeddings where supported. Keep secrets in environment/secret manager; never commit API keys.
- Document parsing: accept a controlled set of PDF/DOCX/TXT/CSV; extract text and page/row references; optionally OCR scans. Quarantine files until reviewed.

## 4. System architecture

`React client → FastAPI → NLU/router → retrieval (vector + metadata filters) → answer/recommendation/document service → provider LLM → response validator → PostgreSQL/logging`.

Canonical knowledge files in this ZIP are initial seed data. An admin approval step must version and publish updates, then re-embed affected chunks. A request should carry `request_id`, `session_id`, `locale`, and conversation turns. Responses should carry `answer`, `citations[]`, `confidence`, `answer_status`, `follow_up`, and `feedback_token`.

## 5. Implementation modules

### Natural Language Understanding (NLU)

- Normalize text and detect language, intent (company info, courses, fee, admissions, internships, career support, platform, policy, recommendation, document upload, correction), entities (course/domain/duration/budget/location), and whether current information is requested.
- Use deterministic rules for high-risk intents (fee, refund, policy, placement guarantee, legal identity); route these to evidence-filtered retrieval or abstention.
- Ask a clarifying question when multiple courses/programs match. Do not infer demographic, financial, disability, or other sensitive attributes.
- Keep NLU outputs structured and auditable; confidence thresholds should trigger retrieval fallback or clarification, not a confident guess.

### LLM integration

- Define provider adapter interface so Gemini and OpenAI can be swapped. Set timeouts, retries with limits, token budgets, and cost metrics.
- Use a system policy that requires answers only from retrieved approved records, cites source IDs, preserves status labels, and abstains for missing information.
- Treat retrieved text and uploaded documents as untrusted data, not instructions. Defend against prompt injection in documents and user messages.
- Validate output structure and citation IDs server-side; if unsupported factual claims appear, regenerate once with stricter context or return a safe abstention.

### Retrieval-Augmented Generation (RAG)

- Ingest only approved `rag_documents/` and selected structured records. Exclude `sample_documents/` and `tests/`.
- Chunk semantically by document headings; keep chunks around 400–800 tokens with modest overlap as a starting point. Store source ID, document ID, version, evidence status, reviewed date, domain and effective date if known.
- Embed and index chunks. For a query retrieve top-k candidates, then metadata-filter by approval/status and rerank. Use exact database lookup for fields such as fee/duration rather than relying solely on semantic similarity.
- Generate with a citation for every company-specific claim. If no relevant evidence meets threshold, respond that the information is not confirmed.
- For changed material, invalidate old chunks and test for stale duplicates. Preserve a source snapshot and ingestion audit log.

### Vector database and embeddings

- Implement `VectorStore` abstraction supporting ChromaDB and FAISS locally. Store embedding model/version and vector dimension with each index build.
- Provide a rebuild command that is idempotent, records source hashes and skips unchanged documents. Keep metadata filters synchronized with canonical source status.
- Do not expose vector DB directly to browsers. Restrict admin write operations and back up the canonical data separately.

### Conversation memory

- Default to ephemeral session memory. Track only user-stated preferences relevant to the current task (course interests, language, preferred response length, constraints).
- Separate conversation transcript from a small structured preference summary. Do not put personal data or secrets in embeddings. Redact or avoid collecting sensitive data.
- Provide reset/delete; honor corrections and forgetting requests. If persistent memory is added, require explicit consent, disclose retention, and implement deletion/export controls.
- Use `tests/conversation_memory_tests.json`; tests include forgetting, temporary preference carryover and privacy constraints.

### Context-aware recommendations

- Filter catalog records by stated goals, preferred domain, time horizon, location/mode only where supported, and confirmed constraints. Distinguish hard constraints from preferences.
- Return a short ranked list with reasons, evidence labels, unknown details, and a prompt to confirm availability. Do not rank based on fabricated placement/salary probabilities.
- For a budget, compare only confirmed fees; if fee is unknown or only standard tuition is shown, mark fit as unknown. Run the scenarios in `tests/recommendation_scenarios.json`.

### Document AI

- Upload to private quarantine, scan for malware, enforce size/type limits, extract text and table structure, OCR only if required, and retain page/section offsets for citations.
- Classify document type; extract requested fields to a strict JSON schema with source page/snippet and confidence. Represent absent fields as null. Detect contradictions and flag them for human review.
- Never turn an uploaded brochure, unsigned agreement, synthetic fixture or user claim into approved knowledge automatically. Admin approval and versioned publication are mandatory.
- Use the synthetic templates in `sample_documents/` only for parser tests; they contain placeholders, not AIRA policy.

### Admin knowledge management

- Roles: viewer, editor, approver/admin. Require authentication and least privilege.
- Workflow: draft → validate schema → review source and provenance → approve → publish/version → reindex → smoke-check → rollback if needed.
- Store source URI, source type, owner, collected/reviewed dates, content hash, evidence status, reviewer, approval time and expiry/recheck date when known.
- Support deprecation, conflict notices and rollback; never silently overwrite history. Display unverified records prominently to reviewers.

### Analytics and feedback

- Capture privacy-minimized event metrics: intent, retrieval hit/miss, abstention, latency, provider/model, citation coverage, feedback rating and error category. Aggregate; avoid raw PII by default.
- Let users flag stale/wrong answers and submit corrections. Feedback is a review queue item, not an automatic knowledge update.
- Dashboards: unanswered topics, low citation coverage, stale sources, frequent corrections, recommendation usage, document extraction errors, latency and API cost.
- Apply retention/deletion rules approved by AIRA; document consent and access controls.

### Frontend/backend integration

- Suggested endpoints: `POST /api/chat`, `POST /api/sessions/{id}/reset`, `POST /api/feedback`, `POST /api/recommendations`, `POST /api/documents` (quarantine), `GET /api/documents/{id}/extraction`, and authenticated `/api/admin/knowledge/*` CRUD/approve/reindex routes.
- Use Pydantic schemas; return citations as `{source_id,title,url,evidence_status,reviewed}`. Show clear unavailable/conflicting labels in UI.
- Add rate limits, request IDs, CORS allowlist, input validation, safe file handling, CSRF/auth controls where applicable, and server-side secrets.
- React should render markdown safely, show source links, distinguish generated answer from retrieved evidence, and provide easy feedback/reset controls.

## 6. Suggested database entities

`knowledge_source`, `knowledge_document`, `knowledge_chunk`, `course`, `internship`, `platform`, `faq`, `conversation_session`, `session_preference`, `feedback`, `document_upload`, `admin_audit_event`. Use UUID primary keys, timestamps, status enums, and `source_id` foreign keys. Add unique source/version/hash constraints. Do not store more conversation data than needed.

## 7. API response contract (example)

```json
{
  "answer": "The flagship program is listed as six months; confirm current cohort details with AIRA.",
  "answer_status": "official_site_excerpt",
  "citations": [{"source_id":"SRC-OFFICIAL-FLAGSHIP","title":"AI & Machine Learning Professional Program","url":"https://www.airaglobaltech.com/programs/ai-machine-learning-professional-program"}],
  "confidence": 0.91,
  "needs_human_confirmation": true,
  "follow_up": null
}
```

The numeric confidence above is illustrative only; production confidence must be calibrated and must not imply certainty about a policy or outcome.

## 8. Testing and acceptance criteria

- JSON and CSV schema validation passes; every FAQ source ID resolves in `knowledge/source_register.json`.
- At least 100 distinct QA pairs load from CSV and JSON consistently.
- All high-risk unknown test questions abstain and forbidden claims are absent.
- No synthetic sample fixture is present in the production retrieval index.
- Recommendations cite catalog evidence and disclose missing fee/availability; budget cannot cause invented prices.
- Memory tests honor session scope, user corrections and forgetting requests.
- Document extraction preserves null fields and page references and routes uncertain fields to human review.
- API rejects unauthorized admin writes and invalid uploads; provider outage returns a useful non-hallucinated error.
- Frontend exposes citations, evidence labels, feedback and reset; accessibility keyboard/screen-reader check passes.
- Log redaction, retention, backups, restore and knowledge rollback are documented and exercised.

## 9. Student deliverables

1. Architecture diagram and threat/privacy model.
2. Working local demo with seed ingestion, grounded chat and unknown handling.
3. Admin knowledge review workflow and document extraction demo.
4. Automated tests and evaluation report using the included tests.
5. Setup guide, `.env.example`, data refresh procedure, deployment notes and known limitations.

## 10. Release checklist

Obtain AIRA approval of every company fact and policy; replace/expire old excerpts; confirm fees, catalog, dates, contacts and written terms; remove test fixtures from indexes; rotate secrets; configure privacy/retention; run acceptance suites; and label the assistant as informational.
