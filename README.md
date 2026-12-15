\# AIRA Assistant Backend



FastAPI backend for the AIRA assistant. It answers from the approved seed data in `seed\_data/`, cites sources, says when information is not confirmed, and provides recommendations, session memory, feedback, document quarantine and admin review.



\## Setup (Windows PowerShell)



&#x20;   python -m venv .venv

&#x20;   .venv\\Scripts\\python.exe -m pip install -r requirements.txt



\## Run



&#x20;   $env:AIRA\_API\_TOKENS = "viewer:change-me-viewer,approver:change-me-approver"

&#x20;   .venv\\Scripts\\python.exe -m uvicorn app.main:app --reload



Open http://127.0.0.1:8000/docs for the interactive API page.



\## Test



&#x20;   .venv\\Scripts\\python.exe -m pytest tests/test\_package.py -q



Expected: 25 passed, 5 xfailed. The xfail cases are features not built yet (platforms, internship tracks, some memory cases).



\## Endpoints



\- GET /api/health

\- POST /api/chat

\- POST /api/sessions/{session\_id}/reset

\- POST /api/recommendations

\- POST /api/feedback

\- POST /api/documents (upload, quarantined)

\- GET /api/documents/{id}/extraction

\- GET /api/admin/documents, POST approve/publish/reject, GET /api/admin/audit (bearer token required)



\## Data and limitations



\- Answers come from rules and the seed data only. No external AI model is called.

\- Feedback and admin data are stored in `aira.db`, created automatically.

\- Uploaded documents are never used for answers unless published by an approver.

\- Not yet built: platform and internship catalogs, automatic re-indexing after publish, PDF/DOCX uploads, production authentication (use per-person tokens), and deployment.

\- Confirm all fees, dates, policies and contacts with AIRA before relying on them.

