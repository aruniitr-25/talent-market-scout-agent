from scout import analysis as a


def posting(**kw):
    base = {"id": "1", "title": "Data Analyst", "company": "Acme", "location": "Bangalore",
            "salary_min": None, "salary_max": None, "salary_predicted": False,
            "created": "", "description": ""}
    return base | kw


def test_dedupe_by_id_and_repost():
    items = [posting(), posting(), posting(id="2"), posting(id="3", company="Other")]
    assert [p["id"] for p in a.dedupe(items)] == ["1", "3"]


def test_skill_variants_count_once_per_posting():
    counts = a.count_skills([{"skills": ["Postgres", "PostgreSQL"]}, {"skills": ["postgresql"]}])
    assert counts["PostgreSQL"] == 2


def test_salary_hourly_predicted_and_missing():
    assert a.annual_salary(posting(salary_min=50, salary_max=50), "us") == 104000
    assert a.annual_salary(posting(salary_min=900000, salary_predicted=True), "in") is None
    assert a.annual_salary(posting(), "in") is None
    assert a.annual_salary(posting(salary_min=25000), "in") is None


def test_salary_stats():
    items = [posting(salary_min=v, salary_max=v) for v in (100000, 200000, 300000, 400000)]
    stats = a.salary_stats(items + [posting()], "in")
    assert (stats["median"], stats["p25"], stats["p75"]) == (250000, 175000, 325000)
    assert stats["disclosed_share"] == 0.8
    assert a.salary_stats([], "in")["median"] is None


def test_title_match():
    assert a.title_matches("Senior Data Analyst - BI", ["Data Analyst"])
    assert not a.title_matches("Data Engineer", ["Data Analyst"])


def test_confidence_and_number_check():
    assert [a.confidence(60), a.confidence(20), a.confidence(3)] == ["High", "Medium", "Low"]
    assert a.numbers_supported("There are 40 jobs", "40 relevant postings")
    assert not a.numbers_supported("There are 99 jobs", "40 relevant postings")
