import re
import threading
import time

SESSION_TTL_SECONDS = 60 * 60  # a session is dropped after one hour of inactivity

INTEREST_KEYWORDS = {
    "ai": "AI/ML",
    "ml": "AI/ML",
    "machine learning": "AI/ML",
    "python": "Python",
    "genai": "Gen AI",
    "gen ai": "Gen AI",
    "cloud": "Cloud & DevOps",
    "devops": "Cloud & DevOps",
    "embedded": "Embedded Systems",
    "robotics": "Robotics",
    "java": "Java",
    "frontend": "Frontend",
    "ui/ux": "UI/UX",
}


class SessionStore:
    def __init__(self):
        self._sessions = {}
        self._lock = threading.Lock()

    def _new_session(self):
        return {"interests": [], "location": None, "language": None,
                "response_length": None, "touched": time.time()}

    def _expire(self):
        cutoff = time.time() - SESSION_TTL_SECONDS
        for sid in [k for k, v in self._sessions.items() if v["touched"] < cutoff]:
            del self._sessions[sid]

    def snapshot(self, session_id):
        with self._lock:
            self._expire()
            s = self._sessions.get(session_id, self._new_session())
            return {
                "interests": list(s["interests"]),
                "location": s["location"],
                "language": s["language"],
                "response_length": s["response_length"],
            }

    def update_from_message(self, session_id, message):
        """Read preferences from the message. Returns an action name for
        forget requests, or None for an ordinary message."""
        text = message.lower()
        with self._lock:
            self._expire()
            s = self._sessions.setdefault(session_id, self._new_session())
            s["touched"] = time.time()

            if "forget" in text:
                if "interest" in text:
                    s["interests"] = []
                    return "interests_cleared"
                self._sessions[session_id] = self._new_session()
                return "session_cleared"

            for keyword, label in INTEREST_KEYWORDS.items():
                if re.search(rf"\b{re.escape(keyword)}\b", text) and label not in s["interests"]:
                    s["interests"].append(label)

            if re.search(r"\bcoimbatore\b", text):
                s["location"] = "Coimbatore"
            for language in ("tamil", "english"):
                if re.search(rf"\b{language}\b", text) and ("prefer" in text or "explanation" in text):
                    s["language"] = language.capitalize()
            if re.search(r"\b(concise|short)\b", text):
                s["response_length"] = "concise"
            elif re.search(r"\bdetailed\b", text):
                s["response_length"] = "detailed"
            return None

    def reset(self, session_id):
        with self._lock:
            self._sessions.pop(session_id, None)