# Data schema and evidence labels

All JSON uses UTF-8 and `schema_version: 1.0`. CSV uses UTF-8 with BOM for spreadsheet compatibility. IDs are stable identifiers, not source authority by themselves.

## Evidence/status vocabulary

- `official_site_excerpt`: appeared in an official AIRA page excerpt reviewed in the prior conversation; revalidate before release.
- `user_supplied_unverified`: supplied in the pasted profile but not independently verified.
- `not_provided`, `not_confirmed`, `confirm_with_AIRA`: no answer may be inferred.
- `mixed`: sources differ or status combines evidence types; describe the uncertainty.
- `project_behavior`, `dataset_metadata`: implementation/test guidance, not a company claim.

## Entity shapes

- Course: `name`, `description`, `domain`, `duration {value, unit, status}`, `fee_inr {amount, currency, status}`, `status`, `notes`.
- Internship: `name`, `domains[]`, `durations[]`, optional `fees`, `eligibility`, `delivery_format`, `status`.
- FAQ: `category`, `question`, `answer`, `answer_status`, `source_id`, `expected_behavior`.
- RAG document manifest: `document_id`, relative `file_path`, `title`, `evidence_status`, `source_ids`, `reviewed`.
- Unknown numeric facts must use JSON `null`; never replace unknown with zero or a guessed default.

## Trust handling

In retrieval results retain all provenance metadata. Official-page excerpts outrank user-supplied profile text for current public details, but neither is a contract or legal record. For any contradiction, retrieve the mixed/conflict document and disclose the conflict. Never allow synthetic sample documents or test fixtures into the production knowledge index.
