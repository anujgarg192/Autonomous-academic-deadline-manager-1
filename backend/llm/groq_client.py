import json
from datetime import datetime, timedelta

from groq import Groq

from config import GROQ_API_KEY


def _client():
    """Create Groq client only when key is configured."""
    if not GROQ_API_KEY or GROQ_API_KEY == "your-groq-api-key-here":
        return None
    return Groq(api_key=GROQ_API_KEY)


def parse_nl_task(text: str):
    """Parse natural language task text into structured fields."""
    client = _client()
    if not client:
        raise RuntimeError("Groq API key is not configured")

    today = datetime.utcnow().strftime("%Y-%m-%d")
    prompt = (
        "You are a task extraction assistant. Extract structured task information from the user message "
        "and return ONLY valid JSON. No explanation. No markdown. Just raw JSON. Return exactly this structure: "
        "{ title: string, deadline: YYYY-MM-DD HH:MM, estimated_hours: float, priority_type: exam | assignment | general, "
        f"difficulty: easy | medium | hard }} Defaults if info is missing: deadline: coming Sunday at 23:59 estimated_hours: 2.0 "
        f"priority_type: general difficulty: medium Today is: {today}"
    )
    response = client.chat.completions.create(
        model="llama-3.1-70b-versatile",
        temperature=0.2,
        messages=[{"role": "system", "content": prompt}, {"role": "user", "content": text}],
    )
    return json.loads(response.choices[0].message.content)


def explain_priority(task_payload: dict):
    """Generate priority explanation text."""
    client = _client()
    if not client:
        raise RuntimeError("Groq API key is not configured")
    system = (
        "You are an academic advisor. Explain in 2-3 sentences why this task has been given its current priority ranking. "
        "Be clear, concise, and encouraging."
    )
    response = client.chat.completions.create(
        model="llama-3.1-70b-versatile",
        temperature=0.4,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": json.dumps(task_payload)}],
    )
    return response.choices[0].message.content


def daily_briefing(payload: dict):
    """Generate short daily briefing under 80 words."""
    client = _client()
    if not client:
        raise RuntimeError("Groq API key is not configured")
    system = (
        "You are a friendly academic coach. Generate a short motivating daily briefing under 80 words. "
        "Be realistic."
    )
    response = client.chat.completions.create(
        model="llama-3.1-70b-versatile",
        temperature=0.5,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": json.dumps(payload)}],
    )
    return response.choices[0].message.content
