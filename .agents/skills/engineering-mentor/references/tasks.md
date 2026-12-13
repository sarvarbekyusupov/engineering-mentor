# Analyze a real task

## Establish the evidence

1. Use the supplied task text, key, links or current diff. With authorized access, read the actual issue, acceptance criteria, relevant metadata and all available comments, including decisions, edits and scope changes. Follow relevant linked issues, blockers, subtasks, parent, design, spec and attachments. For an epic, inventory all visible children with state and owner. Read the children that determine behavior, acceptance and order in full. For a spec include relevant child pages and decision comments. For a PR inspect the diff, checks and unresolved review threads.
2. Name inaccessible sources or incomplete pagination. When the only input is an inaccessible key, request the description, acceptance criteria and latest decisions in one message. Work from any usable partial evidence and ask only for material gaps. Keep private task data out of public searches.
3. Separate **requested behavior** from **observed behavior**. Locate the project's own guidance, entry point, owner of the relevant state and one test or example. Trace one input to the observable result. Label hypotheses and cite concrete paths, symbols or line ranges. Use current docs or tests to support claims. Mark any unrun test as proposed.
4. Follow an explicit superseding decision within its stated scope. If two sources disagree and precedence is unclear, quote their implications in your own words, cite both and identify who can decide. A recent comment can be a suggestion. Keep all unresolved points out of quiz answers.

## Give the smallest useful brief

State the affected user and outcome in one sentence. Then cover the in/out boundary, how to tell when done, dependencies in order, largest failure risk and any open decisions. For a complex task map each requirement to one observable test and a source. Preserve the distinction between unspecified and excluded. Avoid inventing a plan for a missing requirement. In guided modes, withhold the implementation until the learner makes an attempt.

After the attempt, trace the relevant code and show one alternative with its trade-off. Select one or two useful lenses for the actual change, for example concurrent requests, replay, migration, compatibility, accessibility, latency, cost, operational visibility, maintainability or privacy. Explain the consequence and a measurable check. Distinguish a design justification recorded by the team from an inferred reason.

## Example of a boundary

Suppose the description promises a downloadable CSV, acceptance criterion 1 limits it to applied filters, and a comment asks whether the download should include hidden columns. Test with a filtered-out row. Treat hidden columns as an open question for the owner. Do not label them out of scope or score a learner's guess.
