from dataclasses import dataclass

from app.search import SearchIndex

MIN_SCORE = 4.0

NOT_CONFIRMED = (
    "This is not confirmed in the approved AIRA knowledge base. "
    "Please contact AIRA for the current information."
)

HIGH_RISK_RULES = [
    {
        "phrases": ["refund", "money back"],
        "answer": "The refund policy is not confirmed in this knowledge base. Please request the current written policy from AIRA before paying.",
        "source": "SRC-NOT-PROVIDED",
        "status": "not_provided",
    },
    {
        "phrases": ["guarantee", "guaranteed", "salary"],
        "answer": "Placement preparation and support are described, but this dataset does not verify a job guarantee or salary outcome. Review current written terms with AIRA.",
        "source": "SRC-NOT-PROVIDED",
        "status": "not_provided",
    },
    {
        "phrases": ["accredited", "accreditation", "government"],
        "answer": "Accreditation was not established by this dataset. Verify directly with AIRA and the relevant accrediting body.",
        "source": "SRC-NOT-PROVIDED",
        "status": "not_provided",
    },
    {
        "phrases": ["gst", "gstin", "legal name", "registration number"],
        "answer": "The legal entity name and GST number are not provided in this dataset. Request official registration details from AIRA.",
        "source": "SRC-NOT-PROVIDED",
        "status": "not_provided",
    },
    {
        "phrases": ["retention", "data privacy", "privacy policy"],
        "answer": "The student data retention policy was not included in this dataset. Ask AIRA for its current privacy policy.",
        "source": "SRC-NOT-PROVIDED",
        "status": "not_provided",
    },
    {
        "phrases": ["penalty", "bond"],
        "answer": "The existence of a flagship student agreement was mentioned, but its clauses are not included here. Request the current agreement from AIRA.",
        "source": "SRC-OFFICIAL-FLAGSHIP",
        "status": "official_site_excerpt",
    },
    {
        "phrases": ["next admission", "admission date", "required documents", "documents are required"],
        "answer": "Current cohort dates and document requirements were not confirmed. Contact AIRA admissions for the latest checklist.",
        "source": "SRC-NOT-PROVIDED",
        "status": "not_provided",
    },
]

CONFLICT_PHRASES = ["30,000", "30000"]
CONFLICT_ANSWER = (
    "The supplied notes mention an older ₹30,000 figure. The official course-page excerpt "
    "showed ₹40,000 standard tuition for selected listed courses. Confirm the current "
    "course-specific price with AIRA."
)


@dataclass
class Answer:
    answer: str
    answer_status: str
    citations: list
    confidence: float
    needs_human_confirmation: bool
    matched_title: str | None = None


def answer_question(query: str, index: SearchIndex) -> Answer:
    q = query.lower()

    if any(p in q for p in CONFLICT_PHRASES):
        return Answer(CONFLICT_ANSWER, "mixed",
                      ["SRC-USER-PROFILE", "SRC-OFFICIAL-COURSES"], 0.5, True)

    for rule in HIGH_RISK_RULES:
        if any(p in q for p in rule["phrases"]):
            return Answer(rule["answer"], rule["status"], [rule["source"]], 0.7, True)

    if any(w in q for w in ["fee", "cost", "price", "how much"]):
        for record in index.records:
            if record.record_type == "course" and record.title.lower() in q:
                if "Fee: INR None" in record.text:
                    return Answer(
                        f"The current course-specific fee for {record.title} is not confirmed here. Contact AIRA for a current quote.",
                        "not_provided", ["SRC-NOT-PROVIDED"], 0.7, True, record.title)

    hits = index.search(query, top_k=3)
    if not hits or hits[0][0] < MIN_SCORE:
        return Answer(NOT_CONFIRMED, "not_confirmed", ["SRC-NOT-PROVIDED"], 0.3, True)

    score, record = hits[0]
    confidence = round(min(0.85, score / 10), 2)
    return Answer(record.text, record.evidence_status, [record.source_id],
                  confidence, True, record.title)