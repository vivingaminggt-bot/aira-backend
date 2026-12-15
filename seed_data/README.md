# AIRA AI Assistant Project Package

Internship-student project kit for a grounded AI company assistant. Includes structured company and program knowledge, a 126-pair FAQ set, RAG documents, synthetic document fixtures, conversation memory/recommendation/hallucination tests, schemas and a full implementation specification.

## Start here

1. Read `PROJECT_SPEC.md` and `SCHEMA.md`.
2. Review `knowledge/source_register.json`; keep official excerpts separate from user-supplied unverified claims and unknowns.
3. Load only approved files under `rag_documents/` and approved structured records. Never index `sample_documents/` or `tests/` as company facts.
4. Validate current facts with AIRA before building a public or operational assistant.

## Package contents

- Company knowledge: `company_profile.json`, `.md`; `knowledge/company_facts.csv`.
- Courses/curriculum: `courses.json`, `courses.csv`, `courses.md`.
- Internships/training: `internships.json`, `internships.csv`, `internships.md`.
- Platforms: `platforms.json`, `platforms.md`.
- Policies and terms: `policies.json`, `.csv`, `.md`.
- Admissions and career support: `admissions_career_support.json`, `.csv`, `.md`.
- Q&A: `faq.json`, `faq.csv`, `faq.md` (126 distinct questions).
- RAG source set and manifest: `rag_documents/`.
- Document AI test fixtures: `sample_documents/` (synthetic placeholders only).
- Test data: `tests/conversation_memory_tests.json`, `tests/recommendation_scenarios.json`, `tests/hallucination_unknown_tests.json`.
- Governance and schema: `knowledge/source_register.json`, `SCHEMA.md`.
- Student build plan: `PROJECT_SPEC.md`.

## Confirmed vs. unverified

`official_site_excerpt` means a detail appeared in an official AIRA page excerpt reviewed in the previous conversation, not that it is guaranteed current. `user_supplied_unverified` means it came from the pasted company profile and was not independently verified. `not_provided`/`not_confirmed` are explicit unknowns. See source IDs and status fields throughout. For fees, selected course excerpts showed standard tuition of ₹40,000 and three months; the flagship AI/ML program excerpt showed ₹1,00,000 and six months. Confirm current, course-specific details directly with AIRA. No policy, accreditation, placement guarantee or outcome is invented here.

## Validation

Run `python tools/validate_package.py` from this directory. It checks JSON parsing, CSV headers/rows, FAQ count and source IDs, expected files, and RAG manifest references. It does not certify the truth or freshness of company claims.
