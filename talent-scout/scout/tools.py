"""The Adzuna API, exposed to the model as a LangChain tool."""
import os
import time

import requests
from langchain_core.tools import tool

BASE = "https://api.adzuna.com/v1/api/jobs/{country}/search/{page}"


def get_json(url: str, params: dict, attempts: int = 3, sleep=time.sleep) -> dict:
    """GET with backoff for rate limits, timeouts and server errors."""
    last = "unknown error"
    for attempt in range(attempts):
        try:
            response = requests.get(url, params=params, timeout=20)
            if response.status_code == 200:
                return response.json()
            last = f"HTTP {response.status_code}"
            if response.status_code != 429 and response.status_code < 500:
                break  # bad key or bad request: retrying will not help
        except (requests.RequestException, ValueError) as error:
            last = type(error).__name__  # never log the URL: it holds the key
        if attempt < attempts - 1:
            sleep(2 ** attempt * 2)
    raise RuntimeError(f"Adzuna request failed: {last}")


def to_posting(raw: dict) -> dict:
    return {
        "id": str(raw.get("id", "")),
        "title": raw.get("title", ""),
        "company": (raw.get("company") or {}).get("display_name", ""),
        "location": (raw.get("location") or {}).get("display_name", ""),
        "salary_min": raw.get("salary_min"),
        "salary_max": raw.get("salary_max"),
        "salary_predicted": str(raw.get("salary_is_predicted", "0")) == "1",
        "created": raw.get("created", ""),
        "description": raw.get("description", ""),
    }


@tool(response_format="content_and_artifact")
def search_jobs(what: str, country: str, where: str = "", max_days_old: int = 30,
                distance_km: int = 25, max_pages: int = 2):
    """Search real job postings.

    Args:
        what: job title to search for.
        country: two-letter Adzuna country code, e.g. "in" or "us".
        where: city or state. Empty string means the whole country.
        max_days_old: only postings newer than this.
        distance_km: search radius around `where`.
        max_pages: pages of 50 results to read (1-5).
    """
    params = {
        "app_id": os.getenv("ADZUNA_APP_ID"),
        "app_key": os.getenv("ADZUNA_APP_KEY"),
        "what": what,
        "max_days_old": max_days_old,
        "results_per_page": 50,
    }
    if where:
        params |= {"where": where, "distance": distance_km}

    postings, error = [], None
    for page in range(1, max(1, min(max_pages, 5)) + 1):
        try:
            data = get_json(BASE.format(country=country, page=page), params)
        except RuntimeError as exc:
            error = str(exc)  # keep the pages we already have
            break
        results = data.get("results", [])
        postings += [to_posting(r) for r in results]
        if len(results) < 50:
            break

    summary = f"{len(postings)} postings for '{what}' in '{where or country}'"
    if error:
        summary += f" ({error})"
    return summary, {"postings": postings, "error": error}
