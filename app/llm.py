import os

from openai import OpenAI

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")

SYSTEM_PROMPT = """You are the assistant for AIRA Global Tech, an IT training institute in Coimbatore.
Answer general questions helpfully and briefly.
For anything about AIRA's courses, fees, refunds, placements, accreditation, admissions or policies,
use only the reference notes provided. If the notes do not contain the answer, say it is not confirmed
and suggest contacting info@airaglobaltech.com. Never invent prices, dates, guarantees or policies."""

GREETINGS = {"hi", "hello", "hey", "hii", "hiii", "good morning", "good afternoon", "good evening"}


def greeting_reply(message: str) -> str | None:
    text = message.strip().lower().rstrip("!.?")
    if text in GREETINGS:
        return "Hi! How can I help you today? You can ask me about AIRA's courses, fees or admissions."
    return None


def _client() -> OpenAI | None:
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        print("LLM ERROR: GROQ_API_KEY is not set in this server window", flush=True)
        return None
    return OpenAI(api_key=key, base_url=GROQ_BASE_URL, timeout=20)


def ask_llm(message: str, notes: list[str] | None = None) -> str | None:
    """Return the model's answer, or None if the LLM is not configured or fails."""
    client = _client()
    if client is None:
        return None
    context = "\n".join(f"- {n}" for n in (notes or [])) or "(no matching notes)"
    try:
        resp = client.chat.completions.create(
            model=MODEL,
            temperature=0.2,
            max_tokens=500,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Reference notes:\n{context}\n\nQuestion: {message}"},
            ],
        )
        return (resp.choices[0].message.content or "").strip() or None
    except Exception as exc:
        print(f"LLM ERROR: {type(exc).__name__}: {exc}", flush=True)
        return None