"""Lead generation helpers for the AI Lead Generator application."""

import json
import os
import random
import re
from typing import Dict, List

import requests


OPENAI_API_BASE = os.environ.get("OPENAI_API_BASE", "https://api.openai.com/v1")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

LOCATIONS = [
    "Bengaluru, Karnataka",
    "Chennai, Tamil Nadu",
    "Pune, Maharashtra",
    "Hyderabad, Telangana",
    "Delhi, Delhi",
    "Ahmedabad, Gujarat",
    "Kochi, Kerala",
    "Gurgaon, Haryana",
    "Kolkata, West Bengal",
    "Noida, Uttar Pradesh",
]

SUFFIXES = ["Works", "Labs", "Edge", "Solutions", "Systems", "Dynamics", "Creations", "Intel"]


def generate_leads(keyword: str, min_leads: int = 5, max_leads: int = 10) -> List[Dict[str, str]]:
    """Return a list of structured leads for the provided keyword."""
    keyword = (keyword or "").strip()

    if not keyword:
        return []

    target_count = random.randint(min_leads, max_leads)

    if OPENAI_API_KEY:
        try:
            return _generate_ai_leads(keyword, target_count)
        except Exception:
            # When the AI request fails, fall back to handcrafted samples.
            return _generate_sample_leads(keyword, target_count)

    return _generate_sample_leads(keyword, target_count)


def _generate_ai_leads(keyword: str, limit: int) -> List[Dict[str, str]]:
    """Call OpenAI to generate structured JSON leads."""
    endpoint = f"{OPENAI_API_BASE}/chat/completions"
    prompt = (
        f"Generate {limit} business leads in India related to {keyword}."
        " Return JSON array with fields company_name, email, phone, location, website."
    )

    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": "You are a business research assistant."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.4,
        "max_tokens": 600,
    }

    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }

    response = requests.post(endpoint, json=payload, headers=headers, timeout=20)
    response.raise_for_status()

    content = response.json()["choices"][0]["message"]["content"]
    return _parse_ai_response(content, limit)


def _parse_ai_response(content: str, limit: int) -> List[Dict[str, str]]:
    """Normalize raw API output into structured leads."""
    leads = json.loads(content.strip())

    if not isinstance(leads, list):
        raise ValueError("AI response was not a list of leads")

    normalized = []
    for entry in leads[:limit]:
        normalized.append(
            {
                "company_name": str(entry.get("company_name") or "").strip(),
                "email": str(entry.get("email") or "").strip(),
                "phone": str(entry.get("phone") or "").strip(),
                "location": str(entry.get("location") or "").strip(),
                "website": str(entry.get("website") or "").strip(),
            }
        )

    return normalized


def _generate_sample_leads(keyword: str, count: int) -> List[Dict[str, str]]:
    """Return handcrafted leads that look realistic when AI is unavailable."""
    leads = []

    for index in range(count):
        company = f"{keyword.title()} {random.choice(SUFFIXES)}"
        slug = _slugify(f"{company}{index}")
        lead = {
            "company_name": company,
            "email": f"contact@{slug}.in",
            "phone": f"+91{random.randint(6000000000, 9999999999)}",
            "location": random.choice(LOCATIONS),
            "website": f"https://www.{slug}.in",
        }
        leads.append(lead)

    return leads


def _slugify(text: str) -> str:
    """Return a lowercase string safe for URLs and emails."""
    return re.sub(r"[^a-z0-9]", "", text.lower())
