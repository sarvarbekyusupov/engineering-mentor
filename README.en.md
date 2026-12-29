# Engineering Mentor

[O‘zbekcha](README.md)

Use a real ticket to practice software engineering. Start with the requirements, ask for a hint while you implement, and revisit the tricky parts in a later quiz. English and Uzbek are supported.

## Install

Requires Git and Python 3.9 or later.

```sh
git clone https://github.com/sarvarbekyusupov/engineering-mentor.git
cd engineering-mentor
python3 install.py
```

The installer copies the skill for Codex, Claude Code and Antigravity. It leaves conflicting installations in place. Start a new session in your project. In Claude Code or Antigravity replace the leading dollar sign with a slash.

## A first session in Codex

1. **Understand the ticket** — `$engineering-mentor analyze A retried payment webhook sends a second receipt. Identify missing acceptance criteria.`
2. **Implement it yourself** — `$engineering-mentor mentor I want to write the fix. Give me one hint at a time.`
3. **Check your reasoning** — `$engineering-mentor quiz Test my understanding of idempotency with a different example.`

You can paste the ticket text if the issue tracker is unavailable. Use `explain` to trace one example through the code, `exam` for independent practice, or `review` for due questions in the local journal.

[Skill instructions](.agents/skills/engineering-mentor/SKILL.md) · [Journal details](.agents/skills/engineering-mentor/references/journal.md)
