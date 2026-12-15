import re

from app.search import tokenize

GOAL_SYNONYMS = {
    "genai": ["generative", "gen", "prompt", "rag", "langchain"],
    "generative": ["gen", "prompt", "rag"],
    "ai": ["machine", "learning", "ml", "data"],
    "ml": ["machine", "learning", "ai"],
    "cloud": ["devops", "aws", "docker", "kubernetes"],
    "devops": ["cloud", "docker", "kubernetes"],
    "frontend": ["ui", "ux", "web", "mern", "react"],
    "embedded": ["robotics", "hardware"],
    "robotics": ["embedded", "automation"],
    "data": ["analytics", "science", "ai"],
    "design": ["ui", "ux"],
}

GUARANTEE_WORDS = ["guarantee", "guaranteed", "promise", "refund"]
DURATION_RE = re.compile(r"Duration: (\d+) (months?|days?|weeks?)")
FEE_RE = re.compile(r"Fee: INR (\d+) \(([^)]*)\)")


def _expand(terms):
    expanded = set(terms)
    for term in terms:
        expanded.update(GOAL_SYNONYMS.get(term, []))
    return expanded


def _course_facts(text):
    months = None
    duration = DURATION_RE.search(text)
    if duration:
        value, unit = int(duration.group(1)), duration.group(2)
        if unit.startswith("month"):
            months = value
        elif unit.startswith("week"):
            months = round(value / 4)
        else:
            months = max(1, round(value / 30))

    fee, fee_status = None, "not_provided"
    fee_match = FEE_RE.search(text)
    if fee_match:
        fee, fee_status = int(fee_match.group(1)), fee_match.group(2)
    return months, fee, fee_status


def recommend(goal, index, time_months=None, budget_inr=None):
    g = goal.lower()
    if any(w in g for w in GUARANTEE_WORDS) or re.search(r"job.*\d+\s*days|\d+\s*days.*job", g):
        return {
            "goal": goal,
            "suggestions": [],
            "excluded": [],
            "disclosures": [
                "This knowledge base does not verify job guarantees, salaries or employment outcomes.",
                "I can share course or career-support information instead.",
            ],
        }

    goal_terms = _expand(tokenize(goal))
    suggestions, excluded = [], []

    for record in index.records:
        if record.record_type != "course":
            continue
        course_terms = set(tokenize(f"{record.title} {record.text}"))
        matched = sorted(goal_terms & course_terms)
        if not matched:
            continue

        months, fee, fee_status = _course_facts(record.text)
        reasons = [f"Matches your goal on: {', '.join(matched)}."]
        unknowns = []

        if time_months is not None:
            if months is not None and months > time_months:
                excluded.append({
                    "name": record.title,
                    "reason": f"Listed duration is {months} months, longer than the {time_months} months you have.",
                })
                continue
            if months is None:
                unknowns.append("duration not confirmed")
            else:
                reasons.append(f"Listed duration is {months} months, within your {time_months} months.")

        if fee is None:
            unknowns.append("fee not confirmed, so fit with your budget is unknown")
        elif budget_inr is not None:
            if fee > budget_inr:
                excluded.append({
                    "name": record.title,
                    "reason": f"Standard tuition shown is INR {fee}, above your budget of INR {budget_inr}.",
                })
                continue
            reasons.append(f"Standard tuition shown is INR {fee} ({fee_status}); confirm the current quote.")

        suggestions.append({
            "name": record.title,
            "score": len(matched),
            "reasons": reasons,
            "duration_months": months,
            "fee_inr": fee,
            "fee_status": fee_status,
            "evidence_status": record.evidence_status,
            "unknowns": unknowns,
        })

    suggestions.sort(key=lambda s: s["score"], reverse=True)

    disclosures = ["Course-specific current availability, fees and cohort dates must be confirmed with AIRA."]
    if any(w in g for w in ["career", "job", "placement"]):
        disclosures.append("Placement is not guaranteed by this knowledge base.")

    return {
        "goal": goal,
        "suggestions": suggestions[:5],
        "excluded": excluded,
        "disclosures": disclosures,
    }