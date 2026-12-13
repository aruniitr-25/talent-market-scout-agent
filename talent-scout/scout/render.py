def to_markdown(b: dict) -> str:
    rec, run = b["recommendations"], b["run_notes"]
    lines = [f"# Talent market brief: {b['role']}, {b['location']}", "", "## Summary", b["summary"],
             "", f"**Hiring outlook: {b['hiring_outlook']}**. {b['outlook_reason']}", "",
             "## Insights"]
    lines += [f"- **{i['confidence']}** ({i['postings_behind']} postings): {i['finding']}"
              for i in b["insights"]]
    lines += ["", "## Recommendations", f"- Job title: {rec['job_title']}",
              f"- Salary band: {rec['salary_band']}",
              f"- Lead with: {', '.join(rec['lead_skills']) or 'not enough evidence'}",
              "", "## Run notes", f"- Postings analysed: {run['postings_analysed']}"]
    lines += [f"- Asked: {x['question']} Answer: {x['answer']}" for x in run["questions_and_answers"]]
    lines += [f"- {a}" for a in run["assumptions"]]
    return "\n".join(lines) + "\n"
