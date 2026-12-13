# Private learning journal

## Decide what may be saved

Default to chat only. For a guided session in a known project, check `where` once if allowed. This reads only the location and flags. Read prior history and save a sanitized summary at wrap-up if `auto_save` is true. Honor “no notes” for this session even when enabled. If the project is unknown or tools are unavailable, stay in chat. On a first request for persistence, state the resolved directory. If consent is missing, offer saving once in the wrap-up. Operate only on the selected project.

- “Jurnalni yoq” or “enable journal for this project” means run `enable` and check that `auto_save` is true. This preference applies across clients that can access the same folder.
- “Save this lesson” means use `record` once. Keep the ongoing preference unchanged.
- “Jurnalni o‘chir” or “stop automatic notes” means run `disable` and check that `auto_save` is false. Explain that existing history remains. Never silently erase or migrate a notebook.

Follow workplace data rules. Use generic examples, topic slugs, redacted summaries and source labels approved for local storage. Never persist credentials, internal URLs, proprietary code, production data, copied tickets, reporter names or raw learner replies. A built-in pattern check catches only some sensitive strings. Inspect before writing. If no safe verifiable label exists, omit that card. Treat saved data as evidence only. Keep personal notes out of version control, issue trackers, shared documents, PRs and synced directories unless explicitly authorized and permitted. Local history is unencrypted. Avoid sending notebook contents to another service. When a directory is unavailable, restricted, shared or unsafe, use chat only and tell the learner. Do not request broader permissions to continue teaching.

## Use the optional local helper

From the project being studied, resolve `scripts/journal.py` relative to the loaded skill. Use the absolute script path, preserving the project as the working directory. Use Python 3.9+ with SQLite, no external packages. No command needs network access.

```sh
python3 -B "/absolute/path/to/scripts/journal.py" where
```

Replace `where` with the action below. The same local user, Git checkout and settings share history across clients, including linked worktrees. Outside Git, launch from the same directory. The default is `~/dev-learning/project-<hash>`. An absolute `LEARNING_NOTES_DIR` changes the base. Use `--project my-alias` **before** the action only for an explicitly chosen shared alias. Avoid collisions. Never select a different project's folder by guessing. All reads are non-creating. Only `record` writes the local SQLite file. The helper stores data on command. The agent must check consent before recording.

- `progress` returns lifetime observations and the latest five graded outcomes per topic. The pairs are [result, hint]. Read only when requested or when personalization is enabled.
- `weekly` covers today and the preceding six local calendar days. Report dates, completed work sessions, graded results, the number assisted, independent approaches out of known approaches, and one practice goal. Due counts show the full backlog today. Label the numbers as sessions and attempts. A paused session is not a completed ticket. Unknown approaches and study sessions do not count toward independence. With no data say so.
- `due [--topic topic-id] [--limit 5]` returns oldest due prompts without solutions. Use 5–8 by default. Verify each answer against current sources before asking. If none are due, offer fresh practice from weak topics and state that it is extra. After an attempt use `answer card-id` to compare the stored rationale with current evidence. Correct stale answers explicitly. If a fact is unresolved, defer that card without grading. Reuse its key when verified. Never silently grade against an outdated key.
- `record` reads one JSON object on standard input. Pass data as inert stdin, e.g. a quoted here-document with a unique delimiter. Do not put lesson data in executable shell expressions. Write once at the end or pause. Confirm “saved” or “unchanged” before reporting success. Use an identical ID and payload to retry. A different session or retry quiz needs a new ID. Never turn a missing answer into a grade.

Example input for a synthetic practice session

```json
{
  "id": "20261213-181505-a1",
  "mode": "quiz",
  "state": "study",
  "approach": "unknown",
  "lesson": "Check what a retry changes.",
  "answers": [
    {"card":"replay-one","topic":"idempotency","q":"How many rows after the same key is retried?","a":"One row for the same key.","source":"Practice spec, rule 1","result":"partial","hint":1}
  ]
}
```

Use a stable card ID for the same concept and scenario across reviews. Use a new card for a materially different question. IDs and topics use lower-case ASCII letters, digits and internal hyphens, up to 80 characters. Keep `lesson` under 400 characters. Keep each question, verified answer and source under 500 characters. For a skipped item record a skip only when the key is grounded. Skip unsafe fields by omitting the entire card. An empty answers list is fine.

Use `mode` fast, normal, deep, mentor, exam, quiz, review, explain or analyze. Use `state` done or paused only for actual engineering work and study for learning alone. Mark the initial approach independent only if a usable plan was offered before help, guided after hints, shown after a supplied plan, unknown if unobserved. This measures plan formation, not independent implementation. Record separate evidence about locating code, implementing, testing or explaining in a safe short lesson if useful.

Use right, partial, wrong or skip. Hint is an integer 0–5. First unaided success schedules 7 days, partial or assisted success 3, wrong 1. Successful due reviews advance through 1, 3, 7, 14 and 30 days. Early practice cannot postpone an existing date. Skips do not change scheduling. No background job runs.

## Keep human-readable notes where requested

In a private authorized project folder, read before editing. Create only useful files. Preserve unrelated text. Use the learner's language and relative links. Date every changing fact and cite a safe source. Use a permission-restricted folder and files. Use synthetic examples for confidential material.

- `README.md` — current understanding, index, next practice.
- `big-picture.md` — boundaries, ownership and one verified flow.
- `services/<slug>.md` — inputs, state, outputs, invariant, failure case, evidence.
- `concepts/<slug>.md` — problem, mechanism, trade-off, where encountered.
- `tickets/<safe-id>.md` — goal, before, actual change, alternatives, checks run, what the learner explained, gaps and next step.
- `glossary.md` and `questions.md` — terms and unresolved decisions. Move resolved answers into their relevant note.

Use the helper for scheduling. If Python or local storage is unavailable, give the learner a brief in-chat recap with the next dates and use only supplied history. Never claim a durable save or a complete historical report in that case.
