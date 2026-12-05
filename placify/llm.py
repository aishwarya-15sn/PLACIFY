"""Gemini API client for PLACIFY's LLM-only Job Match.

Set GEMINI_API_KEY in the environment. No Anthropic key or SDK is required.
"""
import json
import os
import urllib.error
import urllib.request

DEFAULT_MODEL = "gemini-3.6-flash"

def enabled():
    return bool(os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))

def ask(system, prompt, max_tokens=3500):
    """Send one text request to Gemini and return its text, or None on failure.

    Uses Google's generateContent REST endpoint so PLACIFY does not need an
    additional Python SDK dependency.
    """
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        return None

    model = os.environ.get("PLACIFY_LLM_MODEL", DEFAULT_MODEL)
    url = (f"https://generativelanguage.googleapis.com/v1beta/models/"
           f"{model}:generateContent?key={api_key}")
    body = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": max_tokens,
            "responseMimeType": "application/json",
        },
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            data = json.loads(response.read().decode("utf-8"))
        candidates = data.get("candidates") or []
        if not candidates:
            return None
        parts = candidates[0].get("content", {}).get("parts", [])
        text = "".join(part.get("text", "") for part in parts if isinstance(part, dict))
        return text.strip() or None
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError, TypeError):
        return None
