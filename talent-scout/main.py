"""Command line: python main.py "Data Analyst" "Bangalore" --save samples/clear"""
import argparse
import json
import os
import sys
import uuid
from pathlib import Path

from dotenv import load_dotenv
from langgraph.types import Command

from scout.graph import build_graph
from scout.render import to_markdown


def main():
    parser = argparse.ArgumentParser(description="Talent Market Scout Agent")
    parser.add_argument("role")
    parser.add_argument("location", nargs="?", default="")
    parser.add_argument("--details", default="", help="seniority, remote/on-site, currency")
    parser.add_argument("--save", help="folder for brief.json and brief.md")
    args = parser.parse_args()

    load_dotenv()
    missing = [k for k in ("ADZUNA_APP_ID", "ADZUNA_APP_KEY") if not os.getenv(k)]
    if missing:
        sys.exit(f"Missing in .env: {', '.join(missing)}")

    graph = build_graph()
    config = {"configurable": {"thread_id": str(uuid.uuid4())}, "max_concurrency": 2}
    result = graph.invoke({"role": args.role, "location": args.location,
                           "details": args.details}, config)
    while "__interrupt__" in result:
        answers = [input(f"{q}\n> ") for q in result["__interrupt__"][0].value["questions"]]
        result = graph.invoke(Command(resume=answers), config)  # same thread_id resumes

    brief = result["brief"]
    markdown = to_markdown(brief)
    print(markdown)
    if args.save:
        folder = Path(args.save)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "brief.json").write_text(json.dumps(brief, indent=2), encoding="utf-8")
        (folder / "brief.md").write_text(markdown, encoding="utf-8")


if __name__ == "__main__":
    main()
