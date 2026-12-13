# Talent Market Scout Agent: write-up

## Architecture
A LangGraph `StateGraph` with a typed state. Nodes: assess, ask_user, plan_search, fetch,
broaden, analyse_batch, write_brief. Two conditional edges make the required decisions:
ask or plan, and broaden or analyse. The state keeps the request, the question history, the
plan, the retry count, de-duplicated postings, batch labels and notes. `tags` and `notes` use
an additive reducer so parallel batches do not overwrite each other.

The model reads text (is the request clear, which skills are named, how to word the summary).
Python counts and calculates. This keeps every number traceable to postings, and a summary
containing an unsupported number is replaced.

## Human-in-the-loop
`ask_user` calls `interrupt()` with 1-3 questions. `MemorySaver` stores the state under a
thread id, and `Command(resume=answers)` continues on that thread. An interrupted node re-runs
from its start on resume, so the model call lives in the earlier `assess` node. Answers are
re-checked; after two rounds the agent proceeds and records the assumption.

## Failure modes
- Skills are under-counted because Adzuna returns shortened descriptions.
- Salary figures can rest on very few postings, since many ads disclose no pay.
- A widened search can mix in other locations; the brief says so.
- The hiring outlook is a judgement, not a measurement of talent supply.
- Title-based relevance can trigger broadening when synonyms were present.

## What's next
Plan-approval pause, a small web UI, a LangGraph Store for currency preference, a fuller
skill-alias list or embedding-based merging, and a labelled test set to measure skill accuracy.
