"""Plain Python maths. The LLM never calculates a number that goes in the brief."""
import re
import statistics
from collections import Counter
from datetime import datetime, timezone

SKILL_ALIASES = {
    "postgres": "PostgreSQL", "postgresql": "PostgreSQL",
    "ms excel": "Excel", "microsoft excel": "Excel", "excel": "Excel",
    "powerbi": "Power BI", "power bi": "Power BI", "microsoft power bi": "Power BI",
    "js": "JavaScript", "javascript": "JavaScript",
    "k8s": "Kubernetes", "kubernetes": "Kubernetes",
    "amazon web services": "AWS", "aws": "AWS",
    "sql": "SQL", "python": "Python", "tableau": "Tableau",
}
CURRENCY = {"in": "INR", "us": "USD", "gb": "GBP", "ca": "CAD", "au": "AUD", "sg": "SGD",
            "nz": "NZD", "za": "ZAR", "br": "BRL", "pl": "PLN", "ch": "CHF", "mx": "MXN"}
# Below this a number cannot be a yearly salary. Rough, documented in the README.
MIN_ANNUAL = {"in": 60_000, "us": 15_000, "gb": 12_000}
TITLE_NOISE = {"senior", "junior", "lead", "sr", "jr", "the", "of", "and", "ii", "iii"}


def _clean(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def dedupe(postings: list[dict]) -> list[dict]:
    """Drop repeats by id, and re-posts with the same title, company and place."""
    seen_ids, seen_keys, unique = set(), set(), []
    for p in postings:
        key = (_clean(p["title"]), _clean(p["company"]), _clean(p["location"]))
        repost = bool(key[1]) and key in seen_keys
        if p["id"] in seen_ids or repost:
            continue
        seen_ids.add(p["id"])
        seen_keys.add(key)
        unique.append(p)
    return unique


def title_matches(title: str, variants: list[str]) -> bool:
    """Cheap relevance check used to decide whether to broaden the search."""
    words = set(_clean(title).split())
    for variant in variants:
        wanted = set(_clean(variant).split()) - TITLE_NOISE
        if wanted and wanted <= words:
            return True
    return False


def normalise_skill(skill: str) -> str:
    skill = skill.strip()
    return SKILL_ALIASES.get(skill.lower(), skill.title())


def count_skills(tags: list[dict]) -> Counter:
    """Each skill counts at most once per posting."""
    counts = Counter()
    for tag in tags:
        counts.update({normalise_skill(s) for s in tag["skills"] if s.strip()})
    return counts


def annual_salary(posting: dict, country: str) -> float | None:
    """One yearly figure per posting, or None if missing, estimated or implausible."""
    if posting["salary_predicted"]:
        return None  # Adzuna's own estimate, not what the employer disclosed
    values = [v for v in (posting["salary_min"], posting["salary_max"]) if v and v > 0]
    if not values:
        return None
    value = sum(values) / len(values)
    if country == "us" and 7 <= value <= 300:
        value *= 2080  # hourly rate: 40 hours x 52 weeks
    if value < MIN_ANNUAL.get(country, 1) or (max(values) > 20 * min(values)):
        return None
    return value


def salary_stats(postings: list[dict], country: str) -> dict:
    values = sorted(v for p in postings if (v := annual_salary(p, country)) is not None)
    stats = {"n": len(values), "currency": CURRENCY.get(country, "EUR"),
             "disclosed_share": round(len(values) / len(postings), 2) if postings else 0.0,
             "median": None, "p25": None, "p75": None}
    if values:
        stats["median"] = round(statistics.median(values))
    if len(values) >= 4:  # a middle 50% of fewer points means nothing
        p25, _, p75 = statistics.quantiles(values, n=4, method="inclusive")
        stats["p25"], stats["p75"] = round(p25), round(p75)
    return stats


def age_days(created: str, now: datetime) -> int | None:
    try:
        return (now - datetime.fromisoformat(created.replace("Z", "+00:00"))).days
    except (ValueError, TypeError):
        return None


def demand_stats(postings: list[dict], now: datetime | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    ages = [a for p in postings if (a := age_days(p["created"], now)) is not None]
    employers = Counter(p["company"] for p in postings if p["company"])
    return {"n": len(postings),
            "last_14_days": sum(a <= 14 for a in ages),
            "top_employers": employers.most_common(5)}


def confidence(n: int, share: float = 1.0) -> str:
    """High: 50+ postings and seen in 30%+. Medium: 15+ postings. Otherwise Low."""
    if n >= 50 and share >= 0.3:
        return "High"
    if n >= 15:
        return "Medium"
    return "Low"


def numbers_supported(text: str, facts: str) -> bool:
    """Reject a summary that contains a number we did not give the model."""
    def numbers(s):
        return set(re.findall(r"\d+(?:\.\d+)?", s.replace(",", "")))
    return numbers(text) <= numbers(facts)
