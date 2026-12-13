# Talent Market Scout Agent

Turns a hiring request (role, location) into a short market brief built from real Adzuna job ads.
Built with LangGraph and LangChain.

## Setup
Python 3.10+.

    python -m venv .venv
    source .venv/bin/activate          # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env               # Windows: copy .env.example .env

Fill `.env` with an Adzuna key (developer.adzuna.com) and a Gemini key (aistudio.google.com).

## Run

    python main.py "Data Analyst" "Bangalore" --save samples/clear
    python main.py "Engineer" "Texas" --save samples/ambiguous
    python -m pytest

## Graph

    START -> assess -> (unclear) ask_user -> assess
                    -> (clear) plan_search -> fetch -> (too few, retries < 2) broaden -> fetch
                                                    -> analyse_batch (parallel) -> write_brief -> END

## Confidence thresholds
- High: 50+ postings and present in at least 30% of the sample
- Medium: 15+ postings
- Low: everything else
- Skills are capped at Medium because descriptions are shortened.

"Enough postings" means 30 whose title matches a planned title.

## Known limitations
- Adzuna descriptions are snippets, so skills are under-counted.
- Salary filtering uses rough minimums; hourly conversion is only done for the US.
- No currency conversion.
- Outlook is a model judgement from job ads; candidate supply is not measured.
  With little or no data it defaults to "Competitive" and says why.
- Title matching can miss synonyms.
- Checkpoints are in memory and are lost when the program exits.
